"""What Main Street's painted shop fronts share, on top of the painter (art/lib/oc_painter.py).

A front's own script (art/kit_shopfront_*_painted.py) says its decade, its colours, what is in its windows and its
one flaw; this holds the brushes it uses and the shape every shop has: two party walls, a roof, a back on the alley
and a room behind the door. Each model is

    <name>            the outside: "wall" (the bricks, near neutral in the image, coloured by the material's own
                      colour, so the game can give two copies two colours) and "painted" (everything else)
    inside            the room, one surface ("painted"), so the street can hide it
    solid-colonly     exactly the solid of the shop it replaces

and all three surfaces look at one image. <name>_far is a second model of a few plain boxes with a small picture of
the front, made from this one, so the two cannot disagree.

Paint shade and dirt, never sunlight: the game's sun is real. No words: the names go on separately.
Measured the game's way: x east, y up, z south (the street), zero on the ground in the middle of the lot.
"""
import copy
import importlib
import json
import math
import os
import struct
import sys
import zlib

import numpy as np

import oc_painter as op
from oc_painter import Region, Sheet, Skin, borrow_solid, flip, mix, ramp, rgb
from oc_game import wall_pieces

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
ROOT = os.path.dirname(ART)
SOOT, STAIN, INK = "#5b4a40", "#7a5a3c", "#14161a"
# The one switch. Every shop is built twice from one painting: <shop>_painted with painted shop windows and <shop>_painted_glass with
# windows you can see through. OC_GLASS=0 python3 art/build.py <shop> builds only the painted one, OC_GLASS=1 only the glass one.
KINDS = {"0": (False,), "1": (True,)}.get(os.environ.get("OC_GLASS", ""), (False, True))
FL = 0.104                                                  # the boards you walk on


# ================================================================== the image
class TallSheet(Sheet):
    """The painter's sheet, as tall as its pieces need: the last build's height first, or a hand painting would not fit."""

    def pack(self):
        if self.packed:
            return
        tries = list(range(256, 1537, 64))
        if self.path and os.path.exists(op.layout_of(self.path)):
            with open(op.layout_of(self.path), encoding="utf-8") as f:
                tries.insert(0, json.load(f)["size"][1])
        for self.h in tries:
            if sum((q.w + (0 if q.wrap else 16)) * (q.h + 16) for q in self.pieces) > self.w * self.h:
                continue
            try:
                return super().pack()
            except ValueError:
                pass
        raise SystemExit("TallSheet: the pieces do not fit")

    def lit_windows(self, path, shrink=1):
        """The painter's list, the shop windows last: a see-through front has the same numbers but for those. Kept here
        too: `lit` with the shop windows painted, `lit_glass` without."""
        shop = getattr(self, "shop", [])
        every, self.lamps = self.lamps, [q for q in self.lamps if not any(q is z for z in shop)]
        for self.lamps, name in ((self.lamps, "lit_glass"), (self.lamps + shop, "lit")):
            super().lit_windows(path, shrink)
            with open(path.replace("_sheet.png", "_lit.json"), encoding="utf-8") as f:
                setattr(self, name, next(iter(json.load(f)["models"].values()))["lit"]["windows"])
        self.lamps = every


ROOM = ("room", "stock", "tin", "lamps", "floor", "shelf", "counter")        # the pieces only a room shows


def write_lit(name, size, windows, rooms=()):
    """art/data/<name>_lit.json, as mods/base/painted.json has it. rooms: for each room the shop windows look into, its pieces
    of the image, to light all together or not at all, and as their paint multiplied by the lamp, not a plain glow (a
    window's glass glows flat; a room so lit would be a blank)."""
    def rows(q):
        return ",\n".join("          " + json.dumps(z) for z in q)
    with open(os.path.join(ART, "data", name + "_lit.json"), "w", encoding="utf-8") as f:
        f.write('{\n  "models": {\n    "%s": {\n      "lit": {\n        "image": [%d, %d],\n        "share": 0.6,\n        "lamp": "#ffd08a",\n'
                '        "power": 1.4,\n        "windows": [\n%s\n        ]%s\n      }\n    }\n  }\n}\n'
                % (name, *size, rows(windows), "".join(',\n        "rooms": [\n%s\n        ]' % rows([q]) for q in rooms)))


def lit_of(p, sheet, glass):
    """What lights at night in the image: the windows, then the round lamp on the shop's ceiling; and the room's pieces."""
    windows, rooms = list(sheet.lit_glass if glass else sheet.lit), []
    if "lamps" in p:
        x0, y0, x1, y1 = p["lamps"].uv(*getattr(p["lamps"], "lamp", (0.86, 0.86, 1.54, 1.54)))
        windows.append([int(x0), int(y1), math.ceil(x1), math.ceil(y0)])
        for q in p.values():
            q.uv()
        rooms = [[[q.rect[0], q.rect[1], q.rect[0] + q.rect[2], q.rect[1] + q.rect[3]] for n, q in p.items() if n in ROOM or n.startswith("goods")]]
    return windows, rooms


def far_lit(k, windows, top, pics):
    """The same windows, by the same numbers, in the far copy's small pictures. pics: ("south" or "east", its place on the far image)."""
    out, more = [None] * len(windows), []
    for (pts, uv, _, _), _ in zip(k.quads[:k.inner], k.colours):
        p, uv = np.array(pts), [tuple(q) for q in uv]
        n = np.cross(p[1] - p[0], p[3] - p[0])
        for way, (px, py, pw, ph) in pics:
            axis = 2 if way == "south" else 0
            if n[axis] <= 1e-9 or n[axis] < 0.6 * np.linalg.norm(n) or p[:, 1].min() < -0.01:
                continue
            u0, u1, v0, v1 = uv[0][0], uv[1][0], uv[0][1], uv[3][1]
            if abs(u1 - u0) < 1e-6 or abs(v1 - v0) < 1e-6 or abs(uv[1][1] - v0) > 0.01 or abs(uv[3][0] - u0) > 0.01:
                continue
            for i, (a, b, c, d) in enumerate(windows):
                s, t = sorted(np.clip([(q - u0) / (u1 - u0) for q in (a, c)], 0, 1)), sorted(np.clip([(q - v0) / (v1 - v0) for q in (b, d)], 0, 1))
                if (s[1] - s[0]) * abs(u1 - u0) < 0.5 * (c - a) or (t[1] - t[0]) * abs(v1 - v0) < 0.5 * (d - b):
                    continue
                e = [p[0] + (p[1] - p[0]) * q + (p[3] - p[0]) * z for q, z in ((s[0], t[0]), (s[1], t[1]))]
                x = sorted((q[0] - k.W) / (k.E - k.W) if way == "south" else (k.S - q[2]) / (k.S - k.N) for q in e)
                y = sorted(1 - q[1] / top for q in e)
                box = [int(px + x[0] * pw), int(py + y[0] * ph), math.ceil(px + x[1] * pw), math.ceil(py + y[1] * ph)]
                if out[i] is None:
                    out[i] = box
                elif box != out[i]:
                    more.append(box)
    last = max([i for i, q in enumerate(out) if q] or [-1])
    for i in range(last, -1, -1):                            # one that cannot be seen from there keeps its number: the next one is written over it
        out[i] = out[i] or out[i + 1]
    return out[:last + 1] + more


NAMES = {"brick": "side and back walls brick", "front": "front", "shop1": "shop window left", "shop2": "shop window right", "stair": "door to the stairs",
         "leaf": "door", "over": "glass over the door", "room": "shop wall indoors", "rear": "back window", "roof": "roof", "floor": "shop floor", "tin": "ceiling",
         "counter": "shop counter", "shelf": "shelves indoors", "step": "step", "inwin": "shop window seen from indoors", "cream": "plain stone", "trim": "plain paint",
         "wood": "plain wood", "sign": "sign band", "cornice": "cornice", "crown": "top of the cornice", "column": "column"}


class Atlas:
    """One image and its pieces: add() them all, then paint(). whole() makes the front one piece, the right way up, and
    pieces added with at=(x, y) are painted into it where they stand on the building."""

    def __init__(self, size=512, seed=1, ss=4):
        self.sheet, self.want, self.p, self.big = TallSheet(size, size, ss=ss, seed=seed), [], {}, None

    def add(self, name, px, metres, brush, wrap=False, at=None, label=None):
        """px: width and height in the image (None for a piece of the whole front); metres: what it stands for;
        brush(region) paints it. A wrapped piece is as wide as the image and repeats sideways."""
        self.want.append((name, px, metres, brush, wrap, at, label or NAMES.get(name, name)))

    def whole(self, name, ppm, x0, y0, x1, y1, brush):
        """The front, x0..x1 and y0..y1 on the building, ppm pixels a metre: brush paints the wall, what is added at= goes over it."""
        self.big = (name, x0, y0)
        self.want.append((name, (round((x1 - x0) * ppm), round((y1 - y0) * ppm)), (x1 - x0, y1 - y0), brush, False, None, "front"))

    def paint(self):
        for name, px, (mw, mh), brush, wrap, at, label in self.want:
            if at:
                x, y = at[0] - self.big[1], at[1] - self.big[2]
                r = self.p[self.big[0]].cut(x, y, x + mw, y + mh, label)
            else:
                r = self.sheet.place(*px, mw, mh, wrap=wrap, name=label)
            r.__class__, r.own = Brush, (r.X, r.Y)
            brush(r)
            np.clip(r.px, 0, 1, out=r.px)
            if not at:                                       # what the bare wall comes to, before windows go into it
                r.plain = to_linear(r.px[::4, ::4]).reshape(-1, 3).mean(axis=0)
            self.p[name] = r
        for r in self.p.values():
            if self.big and r is self.p[self.big[0]]:
                r.X, r.Y = r.own
        return self.p


class Brush(Region):
    """The painter's piece of the sheet with a shop front's own strokes."""

    def at(self, x, y):
        """Measure from the building's own zero: the piece's bottom left corner stands at (x, y)."""
        self.X, self.Y = self.own[0] + x, self.own[1] + y
        return self

    def noise(self, sx, sy, octaves=3):
        was, (self.X, self.Y) = (self.X, self.Y), self.own
        n = super().noise(sx, sy, octaves)
        self.X, self.Y = was
        return n

    def edge(self, x0, y0, x1, y1):
        """How far inside a box each point is, metres."""
        return np.minimum(np.minimum(self.X - x0, x1 - self.X), np.minimum(self.Y - y0, y1 - self.Y))

    def frame(self, x0, y0, x1, y1, wide, colour):
        self.fill(colour, np.maximum(self.box(x0, y0, x1, y1) - self.box(x0 + wide, y0 + wide, x1 - wide, y1 - wide), 0))

    def gloom(self, x0, y0, x1, y1, side=0.14, head=0.42, foot=0.0, a=0.6):
        """The shade a recess has: deep at the head, soft at the sides."""
        m = self.box(x0, y0, x1, y1)
        self.shade(m * (1 - ramp(y1 - self.Y, 0.03, head)), "#1a1a22", a)
        self.shade(m * (1 - ramp(np.minimum(self.X - x0, x1 - self.X), 0.0, side)), "#1a1a22", a * 0.75)
        if foot:
            self.shade(m * (1 - ramp(self.Y - y0, 0.0, foot)), "#1a1a22", a * 0.6)

    def gleam(self, m, x0, y0, w, h, at=((0.62, 0.17, 0.32), (0.95, 0.05, 0.26)), lean=0.55, tint="#cfe3df"):
        """Slanting light on glass: (where across, how wide, how strong), in the pane's own width."""
        s = (self.X - x0) + (self.Y - y0) * lean
        t = np.clip((self.Y - y0) / h, 0, 1)
        for a, b, al in at:
            self.light(m * np.clip(1 - np.abs(s - w * a) / (b * w + 0.02), 0, 1) ** 0.7 * ramp(t, 0.02, 0.7), tint, al)

    def paint_wood(self, x0, y0, x1, y1, colour, lit, dark, edge=0.035, a=0.5, sunk=True, inner=None):
        """A panel in painted timber."""
        if inner:
            self.fill(inner, self.box(x0, y0, x1, y1))
        self.raised(x0, y0, x1, y1, edge, lit=lit, dark=dark, a=a, sunk=sunk)

    def chips(self, colour, m=1.0, much=0.76, size=0.09, a=0.6):
        """Paint gone from the high spots, down to what is under it."""
        self.fill(colour, (self.noise(size, size * 0.7, 2) > much) * m, a)

    def splash(self, high=0.42, a=0.7, colour="#5a4836"):
        """Dirt kicked up off the walk."""
        self.shade((1 - ramp(self.Y, 0.0, high)) * (0.45 + 0.75 * self.noise(0.3, 0.2, 3)), colour, a)


# ================================================================== brushes
def brick(r, tone="#d9d4cc", joint="#f4f0e8", long=0.32, high=0.10, vary=0.045, tints=("#c3bab0", "#e6e0d8", "#cdc2b6", "#b3a89e"), chance=0.45, gap=0.018, lip=0.10):
    """Bricks near neutral: the wall material's own colour makes them red, buff or painted."""
    r.blocks(tone, long, high, gap, joint, vary=vary, tints=tints, chance=chance, lip=lip)


def side_wall(r, **k):
    """The party walls and the back: bricks with a long slow weather over them. 12.8 x 2.4 m, meets itself every way."""
    brick(r, **k)
    r.mottle(1.8, 1.1, 0.10, warm=False)
    n = r.noise(1.2, 2.2, 3)
    edge = ramp(np.minimum(r.Y, r.mh - r.Y), 0.0, 0.25)
    r.shade(n ** 2 * edge, "#8a7468", 0.34)


def run_off(r, x0, x1, y, n=5, long=(0.4, 1.2), a=(0.25, 0.55), colour="#8a7468"):
    """What the rain brings down off a sill or a ledge: heavier at its two ends."""
    for k in range(n):
        x = (x0, x1)[k] if k < 2 else r.rng.uniform(x0, x1)
        big = 1.25 if k < 2 else 0.8
        r.drip(x, y, r.rng.uniform(*long) * big, r.rng.uniform(0.05, 0.11) * big, colour, min(0.8, r.rng.uniform(*a) * big))


def crack(r, x, y, steps, way=-1, run=0.16, rise=0.10, pale=0.08):
    """A crack that goes down the joints like a stair from (x, y), and the pale mortar somebody pushed into it."""
    pts = [(x, y)]
    for _ in range(steps):
        a, b = pts[-1]
        go = run * (1 if r.rng.random() < 0.75 else 2) * way
        pts += [(a + go, b), (a + go, b - rise * (1 if r.rng.random() < 0.7 else 2))]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        r.fill("#fbf6ea", r.line(*p, *q, pale * (0.8 + 0.5 * r.rng.random()), 0.015), 0.92)
    for p, q in zip(pts[: len(pts) * 2 // 3], pts[1:]):
        r.shade(r.line(p[0], p[1], q[0], q[1], 0.032), "#2a2220", 0.8)


def patch(r, x0, y0, x1, y1, tone="#f2eee6", tints=("#e4ded4", "#fbf7f0"), long=0.32, high=0.10):
    """A hole made good with newer bricks, toothed into the old ones."""
    row = np.floor(r.Y / high).astype(int)
    tooth = np.where(row % 2 == 0, long / 2, 0.0)
    m = ((r.X >= x0 - tooth) & (r.X < x1 + tooth) & (r.Y >= y0) & (r.Y < y1)).astype(np.float32)
    keep = r.px.copy()
    brick(r, tone=tone, tints=tints, long=long, high=high, chance=0.3, vary=0.025, joint="#c9c4ba")
    r.px[:] = keep * (1 - m[..., None]) + r.px * m[..., None]
    edge = np.clip(r.edge(x0 - long / 2, y0, x1 + long / 2, y1), 0, 1)
    r.shade(m * (1 - ramp(edge, 0.0, 0.10)), "#8a7a6c", 0.35)


def pane(r, x0, y0, x1, y1, seed=0.0, warm=0.0, sky="#5f8088", deep="#1d2a30", lights=True):
    """One sheet of old glass from the street: a dark room, the sky and the roofs over the road in it."""
    m, h, w = r.box(x0, y0, x1, y1), y1 - y0, x1 - x0
    t = np.clip((r.Y - y0) / h, 0, 1)
    r.fill(deep, m)
    r.fill(sky, m * ramp(t, 0.15, 1.05), 0.85)
    line = y0 + h * (0.40 + 0.10 * np.sign(np.sin((r.X + seed) * 3.1)) + 0.05 * np.sign(np.sin((r.X + seed) * 7.7)))
    r.fill("#2a3334", m * (r.Y < line), 0.75)
    if warm:
        r.fill("#c98d45", m * r.oval((x0 + x1) / 2, y0 + h * 0.35, w * 0.6, h * 0.35, 0.8), warm)
    r.gleam(m, x0, y0, w, h, at=((0.75, 0.16, 0.42), (1.05, 0.05, 0.35)), tint="#cfe6e6")
    r.shade(m * (1 - ramp(r.edge(x0, y0, x1, y1), 0.0, 0.14)), "#3a3024", 0.5)
    if lights:
        op.glows(r, x0, y0, x1, y1)


def dressing(r, what, x0, y0, x1, y1):
    """What whoever lives upstairs has in the window: one pane's worth, drawn on the glass."""
    w, h = x1 - x0, y1 - y0
    m = r.box(x0, y0, x1, y1)
    if what.startswith("roller"):                            # a roller blind, "roller40": how far down
        yb = y1 - h * int(what[6:] or 40) / 100.0
        b = r.box(x0, yb, x1, y1)
        r.fill("#d8c08a", b)
        r.shade(b * (0.5 + 0.5 * np.sin(r.X * 34)) * 0.12, SOOT)
        r.fill("#a88b56", r.box(x0, yb, x1, yb + 0.05))
        r.shade(r.box(x0, yb - 0.09, x1, yb), "#101418", 0.6)
        r.fill("#e9d7a6", r.oval((x0 + x1) / 2, yb - 0.10, 0.03, 0.03))
    elif what == "curtain" or what == "drapes":              # two curtains tied back
        c = "#c9b9a0" if what == "curtain" else "#7d3b34"
        for s in (-1, 1):
            mid = (x0 + x1) / 2
            far = np.clip((r.Y - y0) / h, 0, 1)
            reach = w * (0.19 + 0.17 * ramp(far, 0.32, 0.95) + 0.06 * (1 - ramp(far, 0.0, 0.32)))
            q = m * ((r.X < x0 + reach) if s < 0 else (r.X > x1 - reach))
            r.fill(c, q)
            r.shade(q * (0.5 + 0.5 * np.sin(r.X * 46 + s * mid)), INK, 0.30)
            r.shade(q * r.box(x0, y0 + h * 0.30, x1, y0 + h * 0.34), INK, 0.4)
    elif what == "slats":                                    # a venetian blind, one end let down
        yb = y1 - h * 0.62 + (r.X - x0) * 0.16
        b = m * (r.Y > yb)
        r.fill("#cfc9b4", b)
        r.shade(b * (np.sin(r.Y * 72) > 0.1), INK, 0.42)
        r.shade(b * (np.abs(r.X - (x0 + x1) / 2) < 0.02), INK, 0.3)
    elif what == "lamp":                                     # a lamp left on
        cx, cy = x0 + w * 0.62, y0 + h * 0.30
        r.light(m * r.oval(cx, cy + 0.1, w * 0.75, h * 0.5, 0.95), "#f0a94e", 0.55)
        r.fill("#ffd98a", r.poly([(cx - 0.17, cy), (cx + 0.17, cy), (cx + 0.10, cy + 0.22), (cx - 0.10, cy + 0.22)]))
        r.fill("#3a2a20", r.box(cx - 0.015, y0, cx + 0.015, cy))
        r.fill("#e8c997", r.box(x0, y0 + h * 0.66, x1, y1), 0.0)
    elif what == "plant":
        cx = x0 + w * 0.40
        for k in range(9):
            r.fill(("#5b7a3c", "#3f5f31", "#7a9448")[k % 3], r.line(cx, y0 + 0.16, cx - 0.26 + 0.065 * k, y0 + 0.42 + 0.07 * ((k * 2) % 3), 0.05))
        r.fill("#a9552f", r.poly([(cx - 0.13, y0 + 0.20), (cx + 0.13, y0 + 0.20), (cx + 0.09, y0), (cx - 0.09, y0)]))
    elif what == "cooler":                                   # an air conditioner that never left
        r.fill("#b9b2a2", r.box(x0 + 0.06, y0, x1 - 0.06, y0 + 0.36))
        for k in range(6):
            r.fill("#6d675c", r.box(x0 + 0.10, y0 + 0.05 + 0.05 * k, x1 - 0.30, y0 + 0.07 + 0.05 * k))
        r.raised(x0 + 0.06, y0, x1 - 0.06, y0 + 0.36, 0.03)
    elif what == "cat":
        cx = x0 + w * 0.66
        r.fill("#16130f", r.oval(cx, y0 + 0.12, 0.13, 0.15))
        r.fill("#16130f", r.oval(cx + 0.02, y0 + 0.31, 0.075, 0.07))
        r.fill("#16130f", r.poly([(cx - 0.05, y0 + 0.33), (cx - 0.01, y0 + 0.36), (cx - 0.045, y0 + 0.43)]) + r.poly([(cx + 0.09, y0 + 0.33), (cx + 0.04, y0 + 0.36), (cx + 0.08, y0 + 0.43)]) > 0)
    elif what == "boxes":                                    # storage: cartons against the glass
        for a, b, c, d, k in ((0.02, 0.0, 0.55, 0.26, 0), (0.50, 0.0, 0.98, 0.18, 1), (0.10, 0.26, 0.48, 0.44, 2)):
            col = ("#8d6d47", "#a5835a", "#7a5c3c")[k]
            r.fill(col, r.box(x0 + w * a, y0 + h * b, x0 + w * c, y0 + h * d))
            r.raised(x0 + w * a, y0 + h * b, x0 + w * c, y0 + h * d, 0.03, a=0.35)
            r.fill("#cbb488", r.box(x0 + w * (a + c) / 2 - 0.04, y0 + h * b, x0 + w * (a + c) / 2 + 0.04, y0 + h * d), 0.7)


def sash(r, frame, lit, dark, lites=(2, 1), dress=("roller40",), seed=0.0, warm=0.0, arch=0.0, meet=0.5, twin=False, deep=True, side=0.07):
    """An upstairs window filling its piece: a painted frame, a top sash and a bottom one. lites: panes across, in the
    (top, bottom) sash. dress: what hangs in it, drawn behind the bars. arch: how high the round of its head is.
    twin: two windows side by side with a post between."""
    w, h = r.mw, r.mh
    r.fill(dark)
    r.fill(frame, r.box(0.02, 0.02, w - 0.02, h - 0.02))
    halves = ((side, w / 2 - 0.05), (w / 2 + 0.05, w - side)) if twin else ((side, w - side),)
    for i, (x0, x1) in enumerate(halves):
        y0, y1 = 0.09, h - 0.07
        ym = y0 + (y1 - y0) * meet
        for a, b in ((y0, ym - 0.03), (ym + 0.03, y1)):
            pane(r, x0, a, x1, b, seed=seed + i * 1.7 + a, warm=warm if a == y0 else warm * 0.6)
        for d in (dress[i % len(dress)] if twin else dress[0]).split("+"):
            low = d in ("plant", "cooler", "cat", "boxes", "lamp")
            dressing(r, d, x0, y0, x1, ym - 0.03 if low else y1)
        r.fill(frame, r.box(x0, ym - 0.035, x1, ym + 0.035))
        r.fill(lit, r.box(x0, ym + 0.010, x1, ym + 0.035), 0.75)
        r.shade(r.box(x0, ym - 0.10, x1, ym - 0.035), INK, 0.5)
        for n, a, b in ((lites[0], ym, y1), (lites[1], y0, ym)):
            for k in range(1, n):
                x = x0 + (x1 - x0) * k / n
                r.fill(frame, r.box(x - 0.020, a, x + 0.020, b))
                r.fill(lit, r.box(x - 0.020, a, x - 0.006, b), 0.6)
        r.fill(lit, r.box(x0 - 0.02, y0 - 0.03, x1 + 0.02, y0), 0.6)
        r.fill(lit, r.box(x0 - 0.022, y0, x0 - 0.004, y1), 0.45)
    if deep:
        r.gloom(0, 0, w, h, side=0.12, head=0.36, a=0.62)
    if arch:                                                 # the frame follows a round head
        cy = h - arch
        d = np.sqrt(((r.X - w / 2) / (w / 2)) ** 2 + ((r.Y - cy) / arch) ** 2)
        up = (r.Y > cy)
        r.fill(frame, up * ramp(d, 0.80, 0.84))
        r.shade(up * ramp(d, 0.90, 1.0), INK, 0.45)


def casement(r, frame, lit, dark, cols=4, rows=4, dress=("roller30",), seed=0.0, vent=None, warm=0.0, posts=()):
    """A steel window of small panes (1920s, 1930s). dress: what hangs behind each part between the posts (parts of the
    width); vent: the pane (column, row, columns, rows) that swings, drawn as a frame of its own."""
    w, h = r.mw, r.mh
    r.fill(frame)
    x0, x1, y0, y1 = 0.06, w - 0.06, 0.08, h - 0.06
    pane(r, x0, y0, x1, y1, seed=seed, warm=warm)
    cuts = [0.0, *posts, 1.0]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        for d in dress[i % len(dress)].split("+"):
            if d:
                dressing(r, d, x0 + (x1 - x0) * a, y0, x0 + (x1 - x0) * b, y0 + (y1 - y0) * 0.55 if d in ("plant", "cooler", "cat", "boxes", "lamp") else y1)
    for n, a, b, across in ((cols, x0, x1, True), (rows, y0, y1, False)):
        for q in range(1, n):
            v = a + (b - a) * q / n
            r.fill(frame, r.box(v - 0.018, y0, v + 0.018, y1) if across else r.box(x0, v - 0.018, x1, v + 0.018))
            r.fill(lit, r.box(v - 0.018, y0, v - 0.006, y1) if across else r.box(x0, v + 0.006, x1, v + 0.018), 0.55)
    for q in posts:
        v = x0 + (x1 - x0) * q
        r.fill(frame, r.box(v - 0.05, y0, v + 0.05, y1))
        r.fill(lit, r.box(v - 0.05, y0, v - 0.025, y1), 0.6)
    if vent:
        c, q, nc, nq = vent
        a, b = x0 + (x1 - x0) * c / cols, y0 + (y1 - y0) * q / rows
        r.frame(a, b, a + (x1 - x0) * nc / cols, b + (y1 - y0) * nq / rows, 0.045, mix(frame, lit, 0.35))
    r.gloom(0, 0, w, h, side=0.10, head=0.34, a=0.6)


def bay_window(r, side, trim, lit, dark, sill=0.50, head=0.24, dress=("curtain", "roller40", "curtain"), panes=(1, 2, 1), warm=0.0, seed=0.0, panel=True, lights=1):
    """A window that hangs out over the walk, its three sides unrolled (for Front.oriel): side is how wide each slanting side
    is; panels to the sill, a sash in each side (lights: how many in the front one), a band over them."""
    w, h = r.mw, r.mh
    r.fill(trim)
    r.mottle(0.5, 0.4, 0.09)
    cuts = [0.0, side] + [side + (w - 2 * side) * (k + 1) / lights for k in range(lights)] + [w]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        x0, x1, y0, y1 = a + 0.10, b - 0.10, sill + 0.06, h - head - 0.05
        ym = y0 + (y1 - y0) * 0.52
        if panel:
            r.raised(a + 0.08, 0.09, b - 0.08, sill - 0.08, 0.035, sunk=True, lit=lit, dark=dark, a=0.6)
        for lo, hi in ((y0, ym - 0.03), (ym + 0.03, y1)):
            pane(r, x0, lo, x1, hi, seed=seed + 1.7 * i + lo, warm=warm)
        for d in dress[i % len(dress)].split("+"):
            if d:
                dressing(r, d, x0, y0, x1, ym - 0.03 if d in ("plant", "cooler", "cat", "boxes", "lamp") else y1)
        r.fill(trim, r.box(x0, ym - 0.03, x1, ym + 0.03))
        r.fill(lit, r.box(x0, ym + 0.01, x1, ym + 0.03), 0.7)
        for k in range(1, panes[i % len(panes)]):
            x = x0 + (x1 - x0) * k / panes[i % len(panes)]
            r.fill(trim, r.box(x - 0.018, ym, x + 0.018, y1))
        r.fill(lit, r.box(x0 - 0.03, y0 - 0.035, x1 + 0.03, y0), 0.6)
        r.gloom(x0, y0, x1, y1, side=0.08, head=0.30, a=0.55)
        r.fill(lit, r.box(a + 0.012, 0, a + 0.040, h), 0.45)
        r.shade(r.box(b - 0.03, 0, b, h), dark, 0.55)
    r.fill(lit, r.box(0, sill - 0.02, w, sill + 0.02), 0.6)
    r.shade(r.box(0, sill - 0.07, w, sill - 0.02), dark, 0.55)
    r.fill(lit, r.box(0, h - 0.05, w, h - 0.02), 0.6)
    r.shade(r.box(0, h - head, w, h - head + 0.03), dark, 0.6)


def stone(r, colour="#d9d0bc", block=0.0, seam=0.0, joint="#a89a82", stains=0.35):
    """Limestone dressings: a plain piece, cut into blocks if asked."""
    r.fill(colour)
    if block:
        r.blocks(colour, block, seam or r.mh, 0.02, joint, vary=0.03, offset=0.5 if seam else 0.0, lip=0.03)
    r.mottle(0.5, 0.3, 0.07)
    r.mottle(0.08, 0.25, 0.04)
    if stains:
        r.shade(r.noise(0.18, 0.9, 2) ** 2, STAIN, stains)


def column(r, trim, lit, dark, gold):
    """A cast-iron column, one face of it: a panelled foot, flutes, a gilt capital."""
    w, h = r.mw, r.mh
    r.fill(trim)
    n = max(3, int(w / 0.063) - 1)
    for k in range(n):
        x = (k + 0.9) * w / (n + 0.8)
        r.shade(r.box(x - 0.012, h * 0.21, x + 0.012, h * 0.85), dark, 0.75)
        r.light(r.box(x + 0.014, h * 0.21, x + 0.028, h * 0.85), lit, 0.55)
    r.raised(0.04, 0.08, w - 0.04, h * 0.17, 0.03, sunk=True, lit=lit, dark=dark, a=0.6)
    for y in (h * 0.185, h * 0.207, h * 0.85, h * 0.93):
        r.fill(mix(trim, lit, 0.45), r.box(0, y, w, y + 0.05))
        r.shade(r.box(0, y - 0.03, w, y), dark, 0.6)
    r.fill(gold, r.box(0, h * 0.87, w, h * 0.925))
    for k in range(int(w / 0.06)):
        r.shade(r.oval(0.03 + 0.06 * k, h * 0.888, 0.014, 0.07), "#5d3a16", 0.8)
    r.chips("#8f8a7c", r.Y < 0.9, much=0.68, size=0.07)
    r.splash(0.35)


def lintel(r, colour="#d9d0bc"):
    """A flat stone over a window, its keystone cut in the middle."""
    w, h = r.mw, r.mh
    stone(r, colour)
    for a, b in ((-0.13, -0.10), (0.13, 0.10)):
        r.shade(r.line(w / 2 + a, h, w / 2 + b, 0, 0.025), "#6d5f4c", 0.7)
    r.light(r.poly([(w / 2 - 0.12, h), (w / 2 + 0.12, h), (w / 2 + 0.09, 0), (w / 2 - 0.09, 0)]), "#ffffff", 0.25)
    r.light(r.box(0, h - 0.04, w, h), "#ffffff", 0.35)
    r.shade(r.box(0, 0, w, 0.035), "#5a4c3c", 0.5)


def mosaic(r, field="#cfc6b0", line="#5a3a32", dark="#33403e"):
    """The little tiles in a doorway: a field, a border with a key turned in it. No name."""
    w, h = r.mw, r.mh
    r.blocks(field, 0.055, 0.055, 0.012, "#8d8571", vary=0.05, offset=0.5, tints=("#c2b79e", "#dcd4c0"), chance=0.4)
    e = r.edge(0, 0, w, h)
    r.fill(line, (e > 0.12) * (e < 0.20))
    r.fill(dark, (e > 0.26) * (e < 0.36) * ((np.floor(r.X / 0.12) + np.floor(r.Y / 0.12)) % 2 > 0))
    r.fill(line, (e > 0.42) * (e < 0.46))
    r.shade(r.noise(0.9, 0.7, 3) ** 2, STAIN, 0.4)


def swatch(colour, seam=None, rough=0.10, edge=None):
    """A plain painted piece. seam: a dark line every so many metres."""
    def brush(r):
        r.fill(colour)
        r.mottle(0.3, 0.3, rough)
        if seam:
            for k in range(int(r.mw / seam) + 1):
                r.shade(r.box(seam * k, 0, seam * k + 0.03, r.mh), "#2a2622", 0.7)
        if edge:
            r.light(r.box(0, r.mh - edge, r.mw, r.mh), "#ffffff", 0.3)
            r.shade(r.box(0, 0, r.mw, edge), INK, 0.35)
    return brush


def board(r, colour, line, wide=0.028):
    """The sign band over a shop, blank: every shop's own name hangs on it."""
    r.fill(colour)
    r.mottle(1.3, 0.3, 0.07)
    if line:
        r.frame(0.05, r.mh * 0.08, r.mw - 0.05, r.mh * 0.92, wide, line)
    r.shade(ramp(r.Y, r.mh * 0.70, r.mh), INK, 0.4)
    for _ in range(int(r.mw * 1.1)):
        r.drip(r.rng.uniform(0.1, r.mw), r.mh, r.rng.uniform(0.15, 0.4), 0.05, INK, r.rng.uniform(0.15, 0.35))


# ------------------------------------------------------------------ the shop window
def goods(r, y, x0, x1, base, colours, low, high, thin=(0.07, 0.2), fade=0.45):
    """A shelf of things nobody can name: boxes, tins, books, jars."""
    x = x0
    while x < x1 - 0.08:
        bw, bh = r.rng.uniform(*thin), r.rng.uniform(low, high)
        c = mix(colours[int(r.rng.integers(len(colours)))], base, fade)
        if r.rng.random() < 0.25:
            r.fill(c, r.oval(x + bw / 2, y + bh * 0.45, bw / 2, bh * 0.5))
        else:
            r.fill(c, r.box(x, y, min(x + bw, x1), y + bh))
        r.light(r.box(x + bw * 0.15, y, x + bw * 0.28, y + bh), "#fff1d0", 0.10)
        x += bw + r.rng.uniform(0.01, 0.08)


def lamp(r, m, x, y, top, shade="#2f4d44", glow="#f7bf62", r0=0.55, a=0.42, globe=False):
    r.fill("#1f2623", r.box(x - 0.01, y, x + 0.01, top))
    if globe:
        r.fill("#fff0c4", r.oval(x, y, 0.13, 0.13))
        r.shade(r.oval(x + 0.04, y - 0.04, 0.09, 0.09, 0.4), "#c98d45", 0.4)
    else:
        r.fill(shade, r.poly([(x - 0.17, y), (x + 0.17, y), (x + 0.06, y + 0.14), (x - 0.06, y + 0.14)]))
        r.fill("#ffe7a0", r.oval(x, y - 0.01, 0.11, 0.045))
    r.light(m * r.oval(x, y - 0.22, r0, r0, 0.9), glow, a)


MUTED = ("#9c3a28", "#c9973f", "#4d6f6b", "#b9a57c", "#5b4a6a", "#7a7f3a", "#a45b30", "#d8c79c")


def scene(r, what, x0, y0, x1, y1, wall="#4c3a2a", glow="#8a6238", shade="#2f4d44", cloth="#7f2f35"):
    """What is behind the glass: a room any shop could have. No trade, no words, nothing that says shut."""
    m, w, h, c = r.box(x0, y0, x1, y1), x1 - x0, y1 - y0, (x0 + x1) / 2
    t = np.clip((r.Y - y0) / h, 0, 1)
    r.fill(wall, m)
    r.fill(glow, m * r.oval(c, y0 + h * 0.5, w * 0.62, h * 0.48, 0.9), 0.6)
    bed = y0 + 0.13
    if what == "shelves":
        for f in (0.30, 0.50, 0.70):
            y = y0 + h * f
            r.fill(mix(wall, "#000000", 0.45), r.box(x0, y - 0.045, x1, y))
            goods(r, y, x0 + 0.04, x1 - 0.04, wall, MUTED, h * 0.06, h * 0.14)
        r.shade(m * ramp(t, 0.55, 1.0), "#201812", 0.75)
        for f in ((0.28, 0.76) if w > 1.6 else (0.5,)):
            lamp(r, m, x0 + w * f, y0 + h * 0.78, y1, shade=shade)
        r.fill("#a98452", r.box(x0, y0, x1, bed))
        for f, s in ((0.24, 1.0), (0.70, 0.8)):              # two plinths under cloth, a jar on one
            px, ph = x0 + w * f, 0.34 * s
            r.shade(r.oval(px, bed, 0.30, 0.05, 0.4), "#1c1410", 0.7)
            r.fill("#d9cdb2", r.box(px - 0.22, bed - 0.02, px + 0.22, bed + ph))
            r.shade(r.box(px - 0.22, bed, px + 0.22, bed + ph) * (0.5 + 0.5 * np.sin(r.X * 60)), STAIN, 0.35)
        px = x0 + w * 0.24
        r.fill("#6f8f96", r.oval(px, bed + 0.48, 0.10, 0.14) + r.box(px - 0.05, bed + 0.56, px + 0.05, bed + 0.68) > 0)
        r.light(r.box(px - 0.06, bed + 0.40, px - 0.03, bed + 0.60), "#ffffff", 0.45)
    elif what == "slats":                                    # a venetian blind drawn two thirds up over a lit room
        for k in range(3):                                   # frames on the wall
            a = x0 + w * (0.12 + 0.30 * k)
            r.fill("#c8a35a", r.box(a, y0 + h * 0.36, a + w * 0.20, y0 + h * 0.58))
            r.fill(("#5f7470", "#8a7355", "#6b5a66")[k], r.box(a + 0.04, y0 + h * 0.36 + 0.04, a + w * 0.20 - 0.04, y0 + h * 0.58 - 0.04))
        lamp(r, m, x0 + w * 0.5, y0 + h * 0.62, y1, globe=True, a=0.5, r0=0.8)
        r.fill("#9b7a4c", r.box(x0, y0, x1, bed))
        for f in (0.20, 0.80):                               # a fern at each end
            px = x0 + w * f
            for k in range(11):
                r.fill(("#5b7a3c", "#3f5f31", "#7a9448")[k % 3], r.line(px, bed + 0.18, px + (k - 5) * 0.055, bed + 0.36 + 0.06 * ((k * 3) % 4), 0.045))
            r.fill("#8d5236", r.poly([(px - 0.14, bed + 0.24), (px + 0.14, bed + 0.24), (px + 0.10, bed - 0.03), (px - 0.10, bed - 0.03)]))
            r.light(r.box(px - 0.10, bed, px - 0.06, bed + 0.22), "#ffffff", 0.25)
        yb = y0 + h * 0.66
        b = r.box(x0, yb, x1, y1)
        r.fill("#ded6bd", b)
        r.shade(b * (np.sin(r.Y * 78) > 0.0), "#5a4c3c", 0.45)
        for f in (0.12, 0.5, 0.88):
            r.shade(b * (np.abs(r.X - x0 - w * f) < 0.018), "#5a4c3c", 0.55)
        r.fill("#b9ae90", r.box(x0, yb - 0.05, x1, yb + 0.01))
        r.shade(r.box(x0, yb - 0.16, x1, yb - 0.05), "#101010", 0.45)
    elif what == "cafe":                                     # a half curtain on a brass rod, globes over it
        for y in (0.60, 0.74):
            r.fill(mix(wall, "#000000", 0.4), r.box(x0, y0 + h * y - 0.04, x1, y0 + h * y))
            goods(r, y0 + h * y, x0 + w * 0.08, x1 - w * 0.08, wall, MUTED, 0.08, h * 0.10, fade=0.35)
        r.shade(m * ramp(t, 0.6, 1.0), "#201812", 0.6)
        for f in ((0.22, 0.78) if w > 1.6 else (0.5,)):
            lamp(r, m, x0 + w * f, y0 + h * 0.80, y1, globe=True, a=0.5, r0=0.6)
        yr = y0 + h * 0.46
        q = r.box(x0, y0, x1, yr)
        r.fill("#d8cdb4", q)
        r.shade(q * (0.5 + 0.5 * np.sin(r.X * 38 + 0.6 * np.sin(r.X * 9))), "#6d5a48", 0.42)
        r.fill("#a8553c", r.box(x0, y0 + 0.10, x1, y0 + 0.16))
        r.fill("#a8553c", r.box(x0, y0 + 0.20, x1, y0 + 0.22))
        r.fill("#d8ab4e", r.box(x0, yr - 0.02, x1, yr + 0.02))
        for k in range(int(w / 0.16)):
            r.fill("#e9c878", r.oval(x0 + 0.08 + k * 0.16, yr, 0.022, 0.035))
    elif what == "steps":                                    # stepped shelves of cloth, brass and glass, light behind
        r.light(m * r.oval(c, y0 + h * 0.55, w * 0.5, h * 0.42, 0.9), "#e8c98c", 0.35)
        for k in (3, 2, 1, 0):                               # the back step first
            y, a = bed + 0.24 * k, 0.05 + 0.09 * k
            r.fill(mix(cloth, "#000000", 0.08 * k), r.box(x0 + a, y0, x1 - a, y + 0.22) * (r.Y > y - 0.02))
            r.light(r.box(x0 + a, y + 0.19, x1 - a, y + 0.22), "#ffd9b0", 0.35)
            x = x0 + a + 0.12
            while x < x1 - a - 0.12:
                kind = int(r.rng.integers(4))
                col = ("#d8ab4e", "#c9c4b4", "#7fa3a6", "#b0623e")[kind]
                if kind % 2:
                    r.fill(col, r.box(x - 0.045, y + 0.22, x + 0.045, y + 0.40))
                else:
                    r.fill(col, r.oval(x, y + 0.29, 0.07, 0.08))
                r.light(r.oval(x - 0.025, y + 0.32, 0.018, 0.035), "#ffffff", 0.6)
                x += r.rng.uniform(0.22, 0.36)
        r.shade(m * ramp(t, 0.72, 1.0), "#201812", 0.7)
        for f in ((0.2, 0.5, 0.8) if w > 1.6 else (0.5,)):
            r.fill("#ffeab4", r.oval(x0 + w * f, y1 - 0.09, 0.07, 0.035))
            r.light(m * r.poly([(x0 + w * f - 0.05, y1 - 0.08), (x0 + w * f + 0.05, y1 - 0.08), (x0 + w * f + 0.4, y0 + h * 0.4), (x0 + w * f - 0.4, y0 + h * 0.4)]), "#f7d79a", 0.12)
    elif what == "drape":                                    # a heavy curtain drawn to one side, a chair and a standard lamp
        r.fill(mix(wall, "#000000", 0.25), r.box(x0, y0, x1, y0 + h * 0.34))
        r.fill("#c8a35a", r.box(x0 + w * 0.36, y0 + h * 0.48, x0 + w * 0.62, y0 + h * 0.74))
        r.fill("#6d8580", r.box(x0 + w * 0.36 + 0.05, y0 + h * 0.48 + 0.05, x0 + w * 0.62 - 0.05, y0 + h * 0.74 - 0.05))
        r.fill("#53695a", r.oval(x0 + w * 0.36 + 0.2, y0 + h * 0.55, 0.16, 0.10))
        px = x0 + w * 0.80
        lampy = y0 + h * 0.60
        r.fill("#2a1d14", r.box(px - 0.015, bed, px + 0.015, lampy))
        r.fill("#e9c98a", r.poly([(px - 0.20, lampy - 0.02), (px + 0.20, lampy - 0.02), (px + 0.11, lampy + 0.24), (px - 0.11, lampy + 0.24)]))
        r.light(m * r.oval(px, lampy, 0.8, 0.8, 0.9), "#f7bf62", 0.5)
        r.fill("#7a4a2c", r.box(x0 + w * 0.42, bed, x0 + w * 0.70, bed + 0.42) - 0)
        r.fill("#93603a", r.box(x0 + w * 0.42, bed + 0.36, x0 + w * 0.70, bed + 0.46))
        r.fill("#5f7d86", r.oval(x0 + w * 0.56, bed + 0.60, 0.11, 0.15))
        for k in range(7):
            r.fill(("#c98f5a", "#d9b26a", "#8a7a4a")[k % 3], r.line(x0 + w * 0.56, bed + 0.70, x0 + w * 0.56 + (k - 3) * 0.06, bed + 1.02 + 0.05 * (k % 2), 0.022))
        far = x0 + w * (0.20 + 0.10 * ramp(t, 0.35, 1.0))
        q = m * (r.X < far)
        r.fill("#7d3b34", q)
        r.shade(q * (0.5 + 0.5 * np.sin(r.X * 40)), INK, 0.45)
        r.fill("#d8ab4e", q * r.box(x0, y0 + h * 0.34, x1, y0 + h * 0.37))
        q = r.box(x0, y1 - 0.20, x1, y1)
        r.fill("#7d3b34", q * (r.Y > y1 - 0.14 - 0.05 * np.abs(np.sin(r.X * 9))))
        r.shade(q * (0.5 + 0.5 * np.sin(r.X * 40)), INK, 0.35)
    elif what == "modern":                                   # 1962: a pale back wall lit from above, a low bench, a rubber plant
        r.fill(mix(wall, "#d8c9a4", 0.35), m)
        q = m * ((r.X - x0) % 0.42 < 0.018)
        r.shade(q, "#2a1c12", 0.5)
        r.shade(m * ramp(t, 0.72, 1.0), "#1c1712", 0.7)
        r.shade(m * (1 - ramp(t, 0.0, 0.25)), "#1c1712", 0.45)
        n = max(1, int(round(w / 1.05)))
        for k in range(n):                                   # cone lamps on long cords, each its own height
            lx = x0 + w * (k + 0.5) / n + 0.08 * (-1) ** k
            ly = y0 + h * (0.72 + 0.07 * (k % 2))
            r.fill("#1f2623", r.box(lx - 0.01, ly, lx + 0.01, y1))
            col = (cloth, "#d9a441", shade)[k % 3]
            r.fill(col, r.poly([(lx - 0.17, ly - 0.10), (lx + 0.17, ly - 0.10), (lx + 0.03, ly + 0.20), (lx - 0.03, ly + 0.20)]))
            r.fill("#ffeab4", r.box(lx - 0.16, ly - 0.13, lx + 0.16, ly - 0.10))
            r.light(m * r.poly([(lx - 0.15, ly - 0.12), (lx + 0.15, ly - 0.12), (lx + 0.6, y0), (lx - 0.6, y0)]), "#ffd98f", 0.28)
        a, b = x0 + w * 0.30, x1 - w * 0.10
        r.fill("#7a4f2e", r.box(a, bed + 0.30, b, bed + 0.36))                 # a long low bench on hairpin legs
        for q in (a + 0.10, b - 0.10):
            r.fill("#17181a", r.line(q, bed + 0.30, q - 0.06, bed, 0.022) + r.line(q, bed + 0.30, q + 0.06, bed, 0.022))
        x, k = a + 0.12, 0
        while x < b - 0.2:
            c0 = (cloth, "#4f7f86", "#d9a441", "#e4dcc6")[k % 4]
            if k % 3 == 1:
                r.fill(c0, r.oval(x + 0.08, bed + 0.47, 0.09, 0.11))
                r.fill(c0, r.box(x + 0.05, bed + 0.55, x + 0.11, bed + 0.72))
            else:
                r.fill(c0, r.box(x, bed + 0.36, x + 0.20, bed + 0.36 + (0.16, 0.0, 0.30)[k % 3]))
            r.light(r.box(x + 0.01, bed + 0.37, x + 0.04, bed + 0.50), "#ffffff", 0.3)
            x, k = x + r.rng.uniform(0.32, 0.48), k + 1
        px = x0 + w * 0.15                                                      # the plant
        for k in range(9):
            y, d = bed + 0.36 + 0.10 * k, (-1) ** k
            r.fill(("#3f6a3c", "#587f42", "#2f5230")[k % 3], r.oval(px + d * 0.12, y + 0.03, 0.11, 0.05))
        r.fill("#2f4a2c", r.box(px - 0.012, bed + 0.25, px + 0.012, bed + 1.25))
        r.fill("#e4dcc6", r.poly([(px - 0.15, bed + 0.28), (px + 0.15, bed + 0.28), (px + 0.10, bed), (px - 0.10, bed)]))
        r.fill("#8d7a5c", r.box(x0, y0, x1, bed))
    elif what == "racks":                                    # 1950s: tube lights over a pale room, low steel racks end on
        r.fill(mix(wall, "#cfd3bb", 0.45), m)
        r.shade(m * ramp(t, 0.80, 1.0), "#1c1712", 0.35)
        for k in range(3):                                   # the lights, one behind the other
            y, a = y0 + h * (0.93 - 0.075 * k), w * (0.10 + 0.07 * k)
            r.light(r.box(x0, y - 0.22, x1, y + 0.10, soft=0.2), "#eaf0d8", 0.22)
            r.fill("#f6f4de", r.box(x0 + a, y - 0.018, x1 - a, y + 0.018))
        if w > 1.6:                                          # a round clock
            cx = x0 + w * 0.17
            r.fill("#2d3334", r.oval(cx, y0 + h * 0.64, 0.17, 0.17))
            r.fill("#efead8", r.oval(cx, y0 + h * 0.64, 0.145, 0.145))
            r.fill("#2d3334", r.line(cx, y0 + h * 0.64, cx + 0.03, y0 + h * 0.64 + 0.09, 0.02) + r.line(cx, y0 + h * 0.64, cx - 0.09, y0 + h * 0.64 - 0.03, 0.014))
        for row, (base, dim) in enumerate(((0.36, 0.45), (0.21, 0.20), (0.05, 0.0))):
            y = y0 + h * base
            r.fill(mix(shade, "#000000", dim), r.box(x0, y0, x1, y + 0.03))
            goods(r, y + 0.03, x0 + 0.05, x1 - 0.05, wall, MUTED + ("#c9523a", "#d9b24a", "#5f938f"), 0.10, 0.26, thin=(0.10, 0.24), fade=dim * 0.8)
            r.light(r.box(x0, y + 0.01, x1, y + 0.03), "#ffffff", 0.4)
        r.shade(m * (1 - ramp(t, 0.0, 0.22)), "#1c1712", 0.35)
    elif what == "kraft":                                    # to let: brown paper, taped, a hand's width short at the top
        r.fill("#2a2623", m)
        y = y1 - 0.24
        for k in range(3):
            a, b = x0 + w * k / 3 + 0.01, x0 + w * (k + 1) / 3 + 0.05
            q = r.box(a, y0, min(b, x1), y - 0.05 * (k == 1))
            r.fill(mix("#b89668", "#8f7048", 0.25 * k), q)
            r.shade(q * r.noise(0.5, 0.7, 3) ** 2, STAIN, 0.55)
            r.shade(r.box(b - 0.03, y0, b, y), INK, 0.35)
        r.fill("#d9c79a", r.poly([(x0 + w * 0.30, y - 0.30), (x0 + w * 0.36, y - 0.30), (x0 + w * 0.37, y + 0.12), (x0 + w * 0.31, y + 0.12)]), 0.8)
        r.fill("#2a2623", r.poly([(x1 - w * 0.22, y0 + h * 0.46), (x1 - w * 0.02, y0 + h * 0.60), (x1 - w * 0.04, y0 + h * 0.40)]))
        r.fill("#cdae80", r.poly([(x1 - w * 0.22, y0 + h * 0.46), (x1 - w * 0.04, y0 + h * 0.40), (x1 - w * 0.17, y0 + h * 0.36)]))


def shop_glass(r):
    """r.opening is glass onto the shop: at night it glows, or the room behind it does."""
    op.glows(r, r.opening[0], r.opening[2], r.opening[1], r.opening[3])
    r.sheet.shop = getattr(r.sheet, "shop", []) + [r.sheet.lamps[-1]]


def display(r, look, what, bulk=0.72, glass=2.77, head=2.97, bars=(0.5,), base="wood", transom="prism", stripes=None):
    """A shop window whole: what it stands on, the glass with a room behind it, the small panes over. Heights from the
    piece's foot. look: {"trim", "lit", "dark"} paints and what else the brushes ask for."""
    trim, lit, dark = look["trim"], look["lit"], look["dark"]
    w, top = r.mw, r.mh
    r.fill(trim)
    r.mottle(0.6, 0.5, 0.08)
    if base == "wood":
        n = max(1, int(round(w / 0.95)))
        for k in range(n):
            a = 0.07 + k * (w - 0.08) / n
            b = a + (w - 0.08) / n - 0.07
            r.fill(mix(trim, lit, 0.10), r.box(a, 0.11, b, bulk - 0.11))
            r.raised(a, 0.11, b, bulk - 0.11, 0.04, sunk=True, a=0.5, lit=lit, dark=dark)
            r.raised(a + 0.09, 0.20, b - 0.09, bulk - 0.20, 0.03, a=0.45, lit=lit, dark=dark)
        r.chips(look.get("under", "#c9b48a"), r.Y < bulk * 0.75)
    elif base == "tile":
        r.blocks(look.get("tile", "#4a6a72"), 0.152, 0.152, 0.012, look.get("grout", "#c8c2b2"), vary=0.07, offset=0.0, tints=look.get("tiles", ()), chance=0.25, lip=0.05)
        q = r.box(0, bulk, w, top)
        r.fill(trim, q)
        r.fill(look.get("tile2", dark), r.box(0, bulk - 0.15, w, bulk))
    elif base == "chips":                                    # terrazzo or marble slab
        q = r.box(0, 0, w, bulk)
        r.fill(look.get("slab", "#6b6e6c"), q)
        for c, f in ((look.get("chip", "#c9c4b6"), 0.70), (dark, 0.74)):
            r.fill(c, q * (r.noise(0.035, 0.035, 1) > f), 0.65)
        r.shade(q * (np.abs((r.X % 1.05) - 0.01) < 0.012), INK, 0.6)
        r.light(q * ramp(r.Y, bulk * 0.5, bulk), "#ffffff", 0.08)
    r.fill(mix(trim, lit, 0.45), r.box(0, bulk - 0.05, w, bulk + 0.02))
    r.shade(r.box(0, bulk - 0.10, w, bulk - 0.05), INK, 0.45)
    # the glass
    e = look.get("post", 0.06)
    gx0, gx1, gy0, gy1 = e, w - e, bulk + 0.05, glass
    r.opening, r.bars, r.rails = (gx0, gx1, gy0, gy1), [gx0 + (gx1 - gx0) * f for f in bars], []       # what the glass version cuts out
    m = r.box(gx0, gy0, gx1, gy1)
    scene(r, what, gx0, gy0, gx1, gy1, **look.get("scene", {}))
    shop_glass(r)
    gh, gw = gy1 - gy0, gx1 - gx0
    t = np.clip((r.Y - gy0) / gh, 0, 1)
    s = (r.X - gx0) + (r.Y - gy0) * 0.6
    for a, b, al in ((0.55, 0.12, 0.30), (0.78, 0.04, 0.26), (1.55, 0.17, 0.26), (1.80, 0.035, 0.24)):
        r.light(m * np.clip(1 - np.abs(s - a * gw) / (b * gw), 0, 1) ** 0.7, "#cfe3df", al)
    r.fill("#7f9a9c", m * ramp(t, 0.80, 1.0), 0.24)
    r.shade(m * (1 - ramp(r.edge(gx0, gy0, gx1, gy1), 0.0, 0.20)), "#14100e", 0.62)
    for f in bars:
        x = gx0 + gw * f
        r.fill(trim, r.box(x - 0.035, gy0, x + 0.035, gy1))
        r.fill(lit, r.box(x - 0.035, gy0, x - 0.012, gy1), 0.7)
    r.fill(lit, r.box(gx0 - 0.02, gy0 - 0.03, gx1 + 0.02, gy0), 0.55)
    r.fill(lit, r.box(gx0 - 0.03, gy0, gx0 - 0.008, gy1), 0.5)
    # the rail, and the small panes that throw light to the back of the shop
    r.fill(lit, r.box(0, head - 0.05, w, head), 0.6)
    r.fill(dark, r.box(0, glass, w, glass + 0.03), 0.8)
    if transom == "prism":
        n = max(3, int(round(w / 0.42)))
        for k in range(n):
            a = 0.06 + k * (w - 0.10) / n
            b = a + (w - 0.10) / n - 0.04
            q = r.box(a, head + 0.04, b, top - 0.05)
            c = look.get("prism", ("#6f9a86", "#c4a65a", "#86a99a", "#9fb58d"))
            r.fill(mix(c[0], c[1 + int(r.rng.integers(len(c) - 1))], 0.45), q)
            r.shade(q * (0.5 + 0.5 * np.sin(r.Y * 70)), dark, 0.45)
            r.light(q * r.line(a, head + 0.05, b, top - 0.05, 0.10), "#ffffff", 0.35)
    elif transom == "lead":                                  # leaded diamonds, one piece of colour in the middle of each
        q = r.box(0.06, head + 0.04, w - 0.06, top - 0.05)
        r.fill("#9fb0a2", q)
        r.fill("#c9a24e", q * (r.noise(0.25, 0.25, 1) > 0.62), 0.6)
        d = 0.19
        for s in (1, -1):
            f = ((r.X + s * r.Y * 0.8) / d) % 1.0
            r.fill("#23241f", q * (np.abs(f - 0.5) < 0.06))
        r.light(q * ramp(r.noise(0.4, 0.2, 2), 0.55, 0.8), "#ffffff", 0.25)
    elif transom == "plain":
        n = max(1, int(round(w / 1.1)))
        for k in range(n):
            a = 0.06 + k * (w - 0.08) / n
            pane(r, a, head + 0.04, a + (w - 0.08) / n - 0.05, top - 0.05, seed=k * 2.3 + w, warm=0.25)
    elif transom == "painted":                               # glass painted over the year the ceiling came down
        n = max(1, int(round(w / 0.7)))
        for k in range(n):
            a = 0.06 + k * (w - 0.08) / n
            b = a + (w - 0.08) / n - 0.05
            r.fill(mix(trim, "#d8d2c0", 0.55), r.box(a, head + 0.04, b, top - 0.05))
            r.raised(a, head + 0.04, b, top - 0.05, 0.025, sunk=True, lit=lit, dark=dark)
            r.mottle(0.2, 0.2, 0.05)
    r.shade(ramp(r.Y, top - 0.30, top), "#18201e", 0.55)
    r.splash()


def leaf(r, colour, lit="#c98d62", dark="#2a130d", glass=(0.36, 0.93), panels=1, brass="#dcb054", kick=True, seed=0.0):
    """A door leaf: glass over a panel. glass: from and to, of its height."""
    w, h = r.mw, r.mh
    r.fill(colour)
    r.mottle(0.08, 1.0, 0.11)
    if glass:
        a, b = h * glass[0], h * glass[1]
        pane(r, 0.15, a, w - 0.15, b, warm=0.3, seed=seed)
        r.raised(0.12, a - 0.03, w - 0.12, b + 0.03, 0.03, sunk=True, lit=lit, dark=dark)
        r.fill("#ece2c6", r.box(w * 0.36, a + (b - a) * 0.52, w * 0.64, a + (b - a) * 0.68))        # the hours, too small to read
        for k in range(4):
            r.fill("#6a5a4a", r.box(w * 0.39, a + (b - a) * (0.545 + 0.032 * k), w * 0.60, a + (b - a) * (0.557 + 0.032 * k)))
    low, high = 0.24, h * (glass[0] if glass else 0.95) - 0.12
    for k in range(panels):
        y0 = low + (high - low) * k / panels
        y1 = low + (high - low) * (k + 1) / panels - (0.07 if k < panels - 1 else 0)
        r.raised(0.14, y0, w - 0.14, y1, 0.035, sunk=True, lit=lit, dark=dark)
        r.raised(0.20, y0 + 0.06, w - 0.20, y1 - 0.06, 0.025, lit=lit, dark=dark, a=0.4)
    if kick:
        r.fill(mix(brass, "#6a5a3a", 0.35), r.box(0.06, 0.0, w - 0.06, 0.17))
        r.shade(r.box(0.06, 0.0, w - 0.06, 0.17) * r.noise(0.2, 0.05, 2), STAIN, 0.6)
    r.fill(brass, r.box(w - 0.11, h * 0.40, w - 0.05, h * 0.55))
    r.shade(1 - ramp(r.Y, 0, 0.5), "#4a3a2c", 0.5)


def stair_door(r, colour, frame, lit, dark, brass="#d8a94a", glass=(0.44, 0.88), high=2.24, seed=1.0, transom=True):
    """The door to the flat upstairs, shut, with its frame, step and the light over it."""
    w, h = r.mw, r.mh
    r.fill(frame)
    r.mottle(0.2, 0.8, 0.07)
    x0, x1 = 0.09, w - 0.09
    r.fill(colour, r.box(x0, 0, x1, high))
    r.shade(r.box(x0, 0, x1, high) * r.noise(0.07, 1.0, 2), INK, 0.25)
    a, b = high * glass[0], high * glass[1]
    pane(r, x0 + 0.13, a, x1 - 0.13, b, seed=seed, lights=False)
    dressing(r, "curtain", x0 + 0.13, a, x1 - 0.13, b)
    r.raised(x0 + 0.10, a - 0.03, x1 - 0.10, b + 0.03, 0.03, sunk=True, lit=lit, dark=dark)
    mid = (x0 + x1) / 2
    for p, q in ((x0 + 0.11, mid - 0.04), (mid + 0.04, x1 - 0.11)):
        r.raised(p, 0.20, q, a - 0.12, 0.035, sunk=True, lit=lit, dark=dark)
    r.fill(brass, r.box(mid - 0.16, a - 0.095, mid + 0.16, a - 0.055))              # letters
    r.fill(brass, r.oval(x1 - 0.06, high * 0.46, 0.032, 0.036))
    r.fill("#8d7a5a", r.box(x0, 0.0, x1, 0.12))
    r.raised(x0 - 0.05, -0.1, x1 + 0.05, high + 0.05, 0.03, lit=lit, dark=dark, a=0.45)
    if transom:
        r.fill(mix(frame, lit, 0.4), r.box(0, high + 0.05, w, high + 0.15))
        r.shade(r.box(0, high + 0.0, w, high + 0.05), INK, 0.5)
        pane(r, 0.12, high + 0.24, w - 0.12, h - 0.10, warm=0.55, seed=seed + 2)
    r.shade(1 - ramp(r.Y, 0, 0.6), "#4a3a2c", 0.55)
    r.gloom(0, 0, w, h, side=0.12, head=0.30, a=0.6)


# ------------------------------------------------------------------ inside
def ceiling(r, colour="#d9d2c0", tin=True):
    """Pressed tin, 60 cm squares, or plain boards."""
    r.fill(colour)
    r.mottle(0.6, 0.6, 0.04)
    if tin:
        n = int(round(r.mw / 0.6))
        for i in range(n):
            for j in range(int(round(r.mh / 0.6))):
                x, y = i * 0.6, j * 0.6
                r.raised(x + 0.02, y + 0.02, x + 0.58, y + 0.58, 0.025, a=0.28, lit="#ffffff", dark="#6d6252")
                r.raised(x + 0.12, y + 0.12, x + 0.48, y + 0.48, 0.03, a=0.24, lit="#ffffff", dark="#6d6252", sunk=True)
                r.shade(r.oval(x + 0.30, y + 0.30, 0.10, 0.10) - r.oval(x + 0.29, y + 0.31, 0.075, 0.075) > 0.5, "#6d6252", 0.35)


def boards(r, colour="#8a6238", wide=0.125):
    n = int(math.ceil(r.mh / wide))
    for k in range(n):
        y = k * wide
        r.fill(mix(colour, (mix(colour, "#ffffff", 0.18), mix(colour, "#000000", 0.22), mix(colour, "#c9a060", 0.2))[k % 3], r.rng.uniform(0.2, 0.7)), r.box(0, y, r.mw, y + wide))
        r.shade(r.box(0, y, r.mw, y + 0.02), "#2c1a10", 0.6)
        x = r.rng.uniform(0, r.mw)
        r.shade(r.box(x, y, x + 0.03, y + wide), "#2c1a10", 0.7)
    r.mottle(0.8, 0.2, 0.10)
    r.light(r.oval(r.mw / 2, r.mh / 2, r.mw / 2, r.mh * 0.4, 0.8), "#e8c080", 0.12)


def checks(r, a="#d6cdb8", b="#3c4644", size=0.375):
    """Floor tiles, two colours, worn along the middle."""
    k = (np.floor(r.X / size) + np.floor(r.Y / size)) % 2
    r.fill(a)
    r.fill(b, k * np.ones_like(r.Y))
    r.mottle(0.375, 0.375, 0.10, octaves=1)
    r.mottle(0.9, 0.9, 0.08)
    r.shade(((r.X % size) < 0.014).astype(np.float32) + ((r.Y % size) < 0.014) > 0, INK, 0.45)
    r.fill("#a89c86", r.oval(r.mw / 2, r.mh / 2, r.mw * 0.5, r.mh * 0.5, 0.9), 0.18)


def room_wall(r, paint="#c9bd9c", wood="#6b4a30", low=1.05, shelf=True, pictures=True, stripe=None):
    """The shop's long wall, one length of it: boards to the hip, plaster over, a shelf of odds and ends, a few
    frames, a wall lamp. 5.88 m, repeated down the room."""
    w, h = r.mw, r.mh
    r.fill(paint)
    if stripe:
        r.fill(stripe, (np.floor(r.X / 0.14) % 2) * r.box(0, low, w, h * 0.86), 0.35)
    r.mottle(0.9, 0.7, 0.06)
    r.fill(wood, r.box(0, 0, w, low))
    n = int(w / 0.1225)
    for k in range(n):
        r.shade(r.box(k * 0.1225, 0, k * 0.1225 + 0.022, low), INK, 0.45)
    r.fill(mix(wood, "#ffffff", 0.22), r.box(0, low - 0.06, w, low + 0.03))
    r.shade(r.box(0, low - 0.10, w, low - 0.06), INK, 0.5)
    r.fill(mix(wood, "#000000", 0.3), r.box(0, 0, w, 0.16))
    y = h * 0.86
    r.fill(mix(wood, "#ffffff", 0.12), r.box(0, y, w, y + 0.07))
    r.shade(r.box(0, y - 0.05, w, y), INK, 0.3)
    r.fill(mix(paint, "#ffffff", 0.35), r.box(0, y + 0.07, w, h))
    if shelf:
        for sy in (1.42, 1.86, 2.30):
            r.shade(r.box(0.25, sy - 0.18, 2.85, sy - 0.04), INK, 0.22)
            goods(r, sy, 0.30, 2.80, paint, MUTED, 0.14, 0.33, fade=0.10)
            r.fill(mix(wood, "#ffffff", 0.10), r.box(0.22, sy - 0.05, 2.88, sy))
        for x in (0.22, 1.52, 2.82):
            r.fill(wood, r.box(x, 1.37, x + 0.06, 2.66))
    if pictures:
        for x, y, a, b, c in ((3.25, 1.55, 0.62, 0.46, "#6b7f78"), (4.02, 1.45, 0.44, 0.62, "#8f7752"), (4.95, 1.60, 0.52, 0.40, "#5d6a80")):
            r.shade(r.box(x + 0.03, y - 0.04, x + a + 0.03, y + b - 0.02), INK, 0.4)
            r.fill("#3d2a1c", r.box(x, y, x + a, y + b))
            r.fill("#e6dcc2", r.box(x + 0.04, y + 0.04, x + a - 0.04, y + b - 0.04))
            r.fill(c, r.box(x + 0.09, y + 0.09, x + a - 0.09, y + b - 0.09))
            r.fill(mix(c, "#e6dcc2", 0.5), r.box(x + 0.09, y + b * 0.55, x + a - 0.09, y + b - 0.09))
    lx, ly = 3.02 + 1.72, 2.55
    r.light(r.oval(lx, ly, 0.9, 0.8, 0.95), "#ffcf80", 0.40)
    r.fill("#c79a44", r.box(lx - 0.02, ly - 0.22, lx + 0.02, ly))
    r.fill("#fff0c0", r.poly([(lx - 0.12, ly - 0.02), (lx + 0.12, ly - 0.02), (lx + 0.07, ly + 0.18), (lx - 0.07, ly + 0.18)]))
    r.shade(1 - ramp(r.Y, 0, 0.35), INK, 0.4)


def stocked(r, paint="#dcc48c", wood="#a67c50"):
    """The back wall of the shop as the street sees it, 3 m of it: a dresser full to the top, lit from over it."""
    r.fill(paint)
    h = 3.02
    r.fill(mix(wood, "#000000", 0.22), r.box(0.06, 0, 2.94, h))
    for y in (0.95, 1.38, 1.80, 2.20, 2.58):
        goods(r, y, 0.12, 2.88, wood, ("#c9523a", "#e2b04a", "#6f9a94", "#e9dcb8", "#8a6f9c", "#a3a850", "#cf7a44", "#f0e6cc"), 0.18, 0.34, thin=(0.09, 0.24), fade=0.0)
        r.fill(mix(wood, "#ffffff", 0.35), r.box(0.06, y - 0.05, 2.94, y))
        r.shade(r.box(0.06, y - 0.12, 2.94, y - 0.05), INK, 0.32)
    for x in (0.06, 1.46, 2.86):
        r.fill(mix(wood, "#ffffff", 0.18), r.box(x, 0, x + 0.08, h))
    r.fill(wood, r.box(0.06, 0, 2.94, 0.90))
    for k in range(4):
        r.raised(0.14 + 0.70 * k, 0.12, 0.76 + 0.70 * k, 0.80, 0.045, sunk=True, lit="#ffe0b0", dark="#4a2c18")
        r.fill("#e8c068", r.oval(0.45 + 0.70 * k, 0.68, 0.035, 0.035))
    r.fill(mix(wood, "#ffffff", 0.35), r.box(0.0, h - 0.04, 3.0, h + 0.08))
    r.light(r.oval(1.5, 2.4, 2.0, 1.9, 0.9), "#fff0c4", 0.42)


def lit_ceiling(r, colour, tin=True):
    """The ceiling with a round light on it, painted: nothing here shines by itself."""
    ceiling(r, colour, tin)
    c = r.mw / 2
    r.light(r.oval(c, c, 1.2, 1.2, 0.95), "#ffffff", 0.9)
    r.shade(r.oval(c, c, 0.40, 0.40) - r.oval(c, c, 0.36, 0.36) > 0.5, "#8a6a34", 0.8)
    r.fill("#ffffff", r.oval(c, c, 0.34, 0.34, 0.12))


# What stands in the windows behind the glass: four boxes, each painted three ways. A shop shows one set; the others lie ready
# on the same image, and the room's mesh carries their places as its second and third UVs, so to change sets is to swap UVs.
SETS = ("gifts", "home", "food")
SLOTS = (("big", 0.80, 0.54, 0.22), ("tall", 0.50, 0.55, 0.12), ("long", 0.94, 0.40, 0.20), ("low", 0.62, 0.42, 0.24))      # name, wide, high, deep


def thing(r, which, slot):
    w, h, red, blue, pale, gold, green = r.mw, r.mh, "#c9523a", "#4d7f86", "#ece0c4", "#dcae4a", "#7f9a4c"

    def shine(x0, y0, x1, y1):
        r.light(r.box(x0, y0, x1, y1), "#ffffff", 0.45)
    if (which, slot) == ("gifts", "big"):                    # parcels
        r.fill("#6b5238")
        for x0, y0, x1, y1, c, t in ((0.0, 0.0, 0.40, 0.30, "#c39c70", red), (0.40, 0.0, 0.80, 0.26, blue, pale), (0.0, 0.30, 0.43, 0.54, pale, blue), (0.43, 0.26, 0.80, 0.54, red, gold)):
            r.fill(c, r.box(x0, y0, x1, y1))
            r.raised(x0, y0, x1, y1, 0.025, a=0.5)
            r.fill(t, r.box((x0 + x1) / 2 - 0.025, y0, (x0 + x1) / 2 + 0.025, y1))
    elif (which, slot) == ("gifts", "tall"):                 # a picture in a gilt frame
        r.fill("#d0a44c")
        r.raised(0, 0, w, h, 0.05)
        r.fill("#a9cacd", r.box(0.06, 0.06, w - 0.06, h - 0.06))
        r.fill(green, r.box(0.06, 0.06, w - 0.06, 0.24))
        r.fill("#5a7160", r.oval(0.32, 0.27, 0.16, 0.09))
        r.fill("#f4e8be", r.oval(0.36, 0.40, 0.045, 0.045))
    elif (which, slot) == ("gifts", "long"):                 # vases along a velvet step
        r.fill("#7d3b46")
        r.shade(r.box(0, 0.10, w, h), "#2a1418", 0.45)
        for k, c in enumerate((blue, pale, gold, "#a86a86", pale, blue)):
            x = 0.09 + 0.152 * k
            r.fill(c, r.oval(x, 0.19, 0.06, 0.08) + r.box(x - 0.022, 0.22, x + 0.022, 0.33) + r.oval(x, 0.33, 0.04, 0.018) > 0)
            shine(x - 0.035, 0.15, x - 0.015, 0.24)
    elif (which, slot) == ("gifts", "low"):                  # folded cloth
        for k, c in enumerate((blue, pale, red, green)):
            r.fill(c, r.box(0, 0.105 * k, w, 0.105 * (k + 1)))
            r.fill("#f4ecd6", r.box(0.12, 0.105 * k, 0.17, 0.105 * (k + 1)) + r.box(w - 0.17, 0.105 * k, w - 0.12, 0.105 * (k + 1)), 0.8)
            r.shade(r.box(0, 0.105 * k, w, 0.105 * k + 0.025), INK, 0.45)
    elif (which, slot) == ("home", "big"):                   # paint tins, stacked
        r.fill("#4a4038")
        for k in range(8):
            x0, y0 = 0.20 * (k % 4), 0.27 * (k // 4)
            r.fill("#c4c6c0", r.box(x0 + 0.008, y0, x0 + 0.192, y0 + 0.255))
            r.fill((red, blue, gold, green, pale, "#a86a86", blue, red)[k], r.box(x0 + 0.008, y0 + 0.05, x0 + 0.192, y0 + 0.20))
            r.shade(r.box(x0 + 0.14, y0, x0 + 0.192, y0 + 0.255), INK, 0.3)
            shine(x0 + 0.035, y0 + 0.02, x0 + 0.06, y0 + 0.24)
    elif (which, slot) == ("home", "tall"):                  # a wireless set
        r.fill("#9a6234")
        r.raised(0, 0, w, h, 0.03)
        r.fill("#e2c78c", r.oval(w / 2, 0.36, 0.16, 0.14))
        for k in range(5):
            r.fill("#6d4222", r.box(0.10 + 0.068 * k, 0.20, 0.122 + 0.068 * k, 0.51))
        r.fill("#f6e6ae", r.box(0.12, 0.10, w - 0.12, 0.17))
        for x in (0.09, w - 0.09):
            r.fill("#3a2618", r.oval(x, 0.065, 0.03, 0.03))
    elif (which, slot) == ("home", "long"):                  # enamel pots
        r.fill("#6f7a78")
        r.shade(r.box(0, 0.05, w, h), INK, 0.35)
        for k, (c, hi) in enumerate(((pale, 0.30), (red, 0.24), (blue, 0.33), (pale, 0.22))):
            x0 = 0.02 + 0.232 * k
            r.fill(c, r.box(x0, 0.05, x0 + 0.20, hi))
            r.fill("#2b2f33", r.box(x0 - 0.01, hi - 0.012, x0 + 0.21, hi + 0.012) + r.oval(x0 + 0.10, hi + 0.035, 0.025, 0.022) > 0)
            r.shade(r.box(x0 + 0.15, 0.05, x0 + 0.20, hi), INK, 0.3)
            shine(x0 + 0.03, 0.07, x0 + 0.055, hi - 0.03)
    elif (which, slot) == ("home", "low"):                   # a chest of small drawers
        r.fill("#8c5f36")
        for i in range(3):
            for j in range(3):
                r.raised(0.015 + 0.20 * i, 0.015 + 0.135 * j, 0.205 + 0.20 * i, 0.135 + 0.135 * j, 0.015, a=0.6)
                r.fill("#e8c068", r.oval(0.11 + 0.20 * i, 0.075 + 0.135 * j, 0.022, 0.016))
    elif (which, slot) == ("food", "big"):                   # crates of fruit
        r.fill("#c89a5e")
        for y, cs in ((0.0, ("#e8842c", "#f0a040")), (0.27, ("#b8342a", "#d85a3a"))):
            q = r.box(0.02, y + 0.13, 0.78, y + 0.27)
            r.fill("#4a2f1c", q)
            for k in range(10):
                r.fill(cs[k % 2], r.oval(0.06 + 0.075 * k, y + 0.175 + 0.025 * (k % 2), 0.045, 0.045) * q)
            for a in (0.0, 0.07):
                r.fill("#d9ae72", r.box(0, y + a + 0.008, 0.8, y + a + 0.06))
                r.shade(r.box(0, y + a, 0.8, y + a + 0.01), INK, 0.6)
    elif (which, slot) == ("food", "tall"):                  # bottles in a rack
        r.fill("#a87a4a")
        r.fill("#3a2618", r.box(0.03, 0.04, w - 0.03, h - 0.02))
        for k in range(4):
            x = 0.09 + 0.107 * k
            c = ("#4f7a4a", "#b8602c", "#e6dfc4", "#4f7a4a")[k]
            r.fill(c, r.box(x - 0.04, 0.06, x + 0.04, 0.32) + r.poly([(x - 0.04, 0.32), (x + 0.04, 0.32), (x + 0.016, 0.40), (x - 0.016, 0.40)]) + r.box(x - 0.016, 0.40, x + 0.016, 0.50) > 0)
            r.fill(pale, r.box(x - 0.04, 0.14, x + 0.04, 0.24))
            shine(x - 0.028, 0.08, x - 0.012, 0.31)
    elif (which, slot) == ("food", "long"):                  # loaves in a basket
        r.fill("#6b4a2e")
        for k in range(5):
            x = 0.10 + 0.185 * k
            r.fill(("#d99a4e", "#c4803a", "#e2ab60")[k % 3], r.oval(x, 0.21, 0.105, 0.125))
            for d in (-0.04, 0.0, 0.04):
                r.fill("#f0cd92", r.line(x + d - 0.02, 0.24, x + d + 0.02, 0.30, 0.012))
        r.fill("#b98a50", r.box(0, 0, w, 0.18))
        r.shade(r.box(0, 0, w, 0.18) * ((np.floor(r.X / 0.05) + np.floor(r.Y / 0.045)) % 2), "#5a3a1c", 0.5)
        r.fill("#d9ae72", r.box(0, 0.165, w, 0.195))
    else:                                                    # jars of preserves, two rows
        r.fill("#5a4030")
        for k in range(8):
            x0, y0 = 0.02 + 0.15 * (k % 4), 0.21 * (k // 4)
            r.fill(("#c23a34", "#e29a30", "#7a3a66", "#8a9a3a", "#e29a30", "#c23a34", "#d9b24a", "#7a3a66")[k], r.box(x0, y0 + 0.01, x0 + 0.13, y0 + 0.15))
            r.fill("#efe6cf", r.box(x0 + 0.005, y0 + 0.15, x0 + 0.125, y0 + 0.19) + r.box(x0 + 0.03, y0 + 0.05, x0 + 0.10, y0 + 0.10))
            shine(x0 + 0.012, y0 + 0.03, x0 + 0.028, y0 + 0.14)
    r.shade(r.box(0, 0, w, 0.02), INK, 0.4)


def indoors(a, high, paint, wood, px=22.5, tin=True, stock=True, first="gifts", name="room", **k):
    """The room's own pieces, light enough to be read from the street at noon: the long wall, the ceiling with and without a
    light on it, the full back wall, and what stands in the windows. px: pixels a metre; first: the set of goods it shows."""
    paint, wood, over = mix(paint, "#fff4d8", 0.42), mix(wood, "#ffffff", 0.18), "#fff3d8" if tin else "#fbf3e0"
    a.add(name, (round(5.88 * px), round(high * px)), (5.88, high), lambda r: room_wall(r, paint=paint, wood=wood, **k))
    a.add("tin", (52, 52), (2.4, 2.4), lambda r: ceiling(r, over, tin))
    a.add("lamps", (52, 52), (2.4, 2.4), lambda r: lit_ceiling(r, over, tin), label="ceiling with a light")
    if stock:
        a.add("stock", (round(3.0 * px * 1.6), round(high * px * 1.35)), (3.0, high), lambda r: stocked(r, paint, mix(wood, "#c08a50", 0.5)), label="full back wall indoors")
    window_goods(a, first)


def window_goods(a, first="gifts"):
    n = SETS.index(first)
    for i in range(3):
        for slot, w, h, _ in SLOTS:
            which = SETS[(n + i) % 3]
            a.add("goods%d %s" % (i, slot), (round(w * 48), round(h * 48)), (w, h), lambda r, which=which, slot=slot: thing(r, which, slot), label="window goods %s" % which)
    a.sheet.goods = tuple(SETS[(n + i) % 3] for i in range(3))


def shelf_unit(r, wood="#6b5540"):
    """The long side of a shelf island: 2.6 m, three shelves, things on them."""
    w, h = r.mw, r.mh
    r.fill(mix(wood, "#000000", 0.55))
    n = 3
    for k in range(n):
        y = 0.12 + k * (h - 0.14) / n
        goods(r, y, 0.08, w - 0.08, wood, MUTED, 0.16, (h - 0.14) / n * 0.72, fade=0.08)
        r.shade(r.box(0, y + (h - 0.14) / n - 0.16, w, y + (h - 0.14) / n), INK, 0.6)
        r.fill(mix(wood, "#ffffff", 0.12), r.box(0, y - 0.05, w, y))
        r.fill("#e2d6b6", r.box(0.1, y - 0.045, w - 0.1, y - 0.008), 0.35)
    r.fill(mix(wood, "#ffffff", 0.18), r.box(0, h - 0.06, w, h))
    for x in (0.0, w - 0.07):
        r.fill(wood, r.box(x, 0, x + 0.07, h))
    r.fill(mix(wood, "#000000", 0.3), r.box(0, 0, w, 0.08))


def counter(r, wood="#6b4327", top="#a5713f"):
    r.fill(wood)
    r.mottle(0.1, 0.6, 0.10)
    n = max(1, int(round(r.mw / 0.7)))
    for k in range(n):
        a = r.mw / n * k
        r.raised(a + 0.07, 0.14, a + r.mw / n - 0.07, r.mh * 0.80, 0.045, sunk=True, lit=mix(wood, "#ffd9a0", 0.45), dark="#24120a")
    r.fill(top, r.box(0, r.mh * 0.90, r.mw, r.mh))
    r.shade(r.box(0, r.mh * 0.86, r.mw, r.mh * 0.90), INK, 0.5)
    r.shade(1 - ramp(r.Y, 0, 0.3), "#1a100c", 0.5)


def street_glass(r, frame="#3a3a34"):
    """The shop window from inside: the street, too bright to see well."""
    w, h = r.mw, r.mh
    r.fill(mix(frame, "#000000", 0.35))
    y0, y1 = h * 0.22, h * 0.80
    m = r.box(0.07, y0, w - 0.07, y1)
    r.fill("#c9d4d2", m)
    r.fill("#a89a8a", m * (r.Y < y0 + (y1 - y0) * (0.62 + 0.10 * np.sign(np.sin(r.X * 4.1 + 1)))))
    r.fill("#8f8478", m * (r.Y < y0 + (y1 - y0) * 0.62) * (np.sin(r.X * 11) > 0.45) * (r.Y > y0 + (y1 - y0) * 0.34))
    r.fill("#b9b4a8", m * (r.Y < y0 + (y1 - y0) * 0.22))
    r.light(m, "#fff6e0", 0.30)
    r.fill("#d2dcc8", r.box(0.07, h * 0.845, w - 0.07, h * 0.965))
    r.shade(r.box(0, 0, w, y0), INK, 0.25)
    for x in (w * 0.5,):
        r.fill(mix(frame, "#000000", 0.35), r.box(x - 0.03, y0, x + 0.03, y1))


def rear_window(r, frame="#5a5a50", wall="#cfc6b4", seed=0.0, bars=True):
    """An alley window with its stone sill and head, dirty, and barred on the ground floor."""
    w, h = r.mw, r.mh
    r.fill(wall)
    r.mottle(0.3, 0.3, 0.08)
    x0, x1, y0, y1 = 0.08, w - 0.08, 0.14, h - 0.14
    r.fill(frame, r.box(x0, y0, x1, y1))
    ym, xm = (y0 + y1) / 2, w / 2
    for a, b in ((x0 + 0.06, xm - 0.02), (xm + 0.02, x1 - 0.06)):
        for c, d in ((y0 + 0.06, ym - 0.03), (ym + 0.03, y1 - 0.05)):
            pane(r, a, c, b, d, seed=a + c + seed)
    r.shade(r.box(x0, y0, x1, y1) * (0.3 + 0.7 * r.noise(0.3, 0.4, 2)), STAIN, 0.40)
    r.shade(r.box(x0, y1 - 0.24, x1, y1) * ramp(r.Y, y1 - 0.26, y1), "#14141a", 0.8)
    r.shade(r.box(0, 0, w, 0.04), STAIN, 0.7)


def roof(r, colour="#6a655c"):
    """Tar and gravel, turned over at each join: black seams, brushed streaks, an old puddle gone pale."""
    r.fill(colour)
    r.mottle(1.6, 1.6, 0.16)
    r.mottle(0.2, 0.2, 0.08)
    s = r.mw / 6.0
    r.fill("#9a9282", r.oval(4.1 * s, 1.9 * s, 1.3 * s, 0.8 * s, 0.5) * (0.4 + 0.6 * r.noise(0.7, 0.7)), 0.55)
    for x in (0.0, 2.0, 4.0, 6.0):
        r.fill("#2c2a2a", r.line(x * s, 0, x * s + 0.03, r.mh, 0.16, 0.05), 0.8)
    for _ in range(9):
        a, y = r.rng.uniform(0, r.mw * 0.8), r.rng.uniform(0.3, r.mh - 0.3)
        r.fill("#2f2c2b", r.line(a, y, a + r.rng.uniform(0.6, 2.0), y + r.rng.uniform(-0.3, 0.3), r.rng.uniform(0.08, 0.22), 0.05), 0.6)


def step(r, colour="#a89c86"):
    r.fill(colour)
    r.mottle(0.5, 0.4, 0.12)
    r.mottle(0.06, 0.06, 0.05)
    r.shade(r.noise(0.7, 0.5) ** 2, STAIN, 0.35)


# ================================================================== the shape
class Front(Skin):
    """The seen faces, each in one of three surfaces, outside or in the room."""

    def __init__(self, sheet, p, name, deep, wide):
        super().__init__(sheet)
        self.p, self.name, self.deep = p, name, deep
        self.W, self.E, self.N, self.S = -wide / 2, wide / 2, -deep / 2.0, deep / 2.0
        self.role = "painted"
        self.thin = False                                    # thin things (columns, ribs) that cast no shade
        self.brick_role = "wall"                             # "painted" where the sides were never painted like the front
        self.small, self.smalls = False, []                  # sills and hoods: their shade on the wall is painted, not baked
        self.room_box = None                                 # x0, x1, y0, y1, z0, z1 of the room
        self.recess = None                                   # x0, x1 and back of the doorway's floor, which the room's floor leaves out
        self.glass, self.windows, self.hidden, self.panes = NOW_GLASS, [], [], []
        self.sill, self.show, self.swaps = 0.39, 5, {}       # with glass: how deep the shelf behind it is, how many things stand on them all

    def quad(self, pts, uv, tint=1.0, role=None):
        super().quad(pts, uv, tint, role if role not in (None, "painted") else self.role)
        self.smalls.append(2 if self.thin else self.small)

    def quad_uv(self, pts, corners, tint=1.0, role="painted"):
        super().quad_uv(pts, corners, tint, self.role if role == "painted" else role)
        self.smalls.append(2 if self.thin else self.small)

    def shape4(self, pts, uvs, tint=1.0):
        """Any four corners, each with its own place in the image (sheet pixels)."""
        self.quad_uv(pts, [tuple(u) for u in uvs], tint)

    def on(self, role):
        """What the next faces are: "wall", "painted", or "room" (painted, and the first of them starts the inside)."""
        if role == "room":
            if self.inner is None:
                self.start_inside()
            role = "painted"
        self.role = role
        return self

    # --- the front wall: one painted picture of it, with holes
    def facade(self, reg, x0, x1, y0, y1, z, holes=(), ox=None, oy=None, cut_y=(), tint=1.0, flipx=False):
        """The wall from x0 to x1 and y0 to y1 at z, less its holes (middle, width, sill, head). reg's own zero stands
        at (ox, oy)."""
        ox, oy = x0 if ox is None else ox, y0 if oy is None else oy
        for a, b, c, d in wall_pieces(x0, x1, y0, y1, holes):
            cuts = [c] + [q for q in cut_y if c + 0.05 < q < d - 0.05] + [d]
            for lo, hi in zip(cuts, cuts[1:]):
                uv = reg.uv(a - ox, lo - oy, b - ox, hi - oy)
                if flipx:
                    uv = reg.uv(reg.mw - (a - ox), lo - oy, reg.mw - (b - ox), hi - oy)
                self.south(a, b, lo, hi, z, uv, tint=tint)

    def window(self, uv, cx, wide, y0, y1, z, back=0.14, reveal=None, sill=None, head=None, over=0.10, out=0.10, high=0.13, hood=0.22, sill_uv=None, sides="LR"):
        """An opening's glass, set back in the wall, its two sides and head, and a stone sill and head that stand out."""
        x0, x1 = cx - wide / 2, cx + wide / 2
        was = self.role
        self.role, self.small = "painted", True
        self.south(x0, x1, y0, y1, z - back, uv)
        if reveal:
            self.role = "wall"
            if "L" in sides:
                self.east(z - back, z, y0, y1, x0, reveal, tint=0.72)
            if "R" in sides:
                self.west(z - back, z, y0, y1, x1, reveal, tint=0.72)
            self.down(x0, x1, z - back, z, y1, reveal, tint=0.55)
        self.role = "painted"
        if sill:
            self.box(x0 - over, x1 + over, y0 - high, y0, z, z + out, sill, "SDEW")
            self.up(x0 - over, x1 + over, z - back, z + out, y0, sill)
        elif reveal:
            self.up(x0, x1, z - back, z, y0, sill_uv or uv)
        if head:
            self.box(x0 - over, x1 + over, y1, y1 + hood, z, z + out * 0.8, head, "SUDEW")
        self.role, self.small = was, False

    def round_head(self, reg, cx, wide, y0, spring, top, z, x0, x1, back=0.14, ox=0.0, oy=0.0, n=6, reveal=None):
        """A round-headed hole in the wall between x0 and x1, from its sill y0 to `top`: the wall round it (one picture
        `reg`, whose zero stands at ox, oy) and the shade under the arch."""
        rad = wide / 2
        a, b = cx - rad, cx + rad
        self.role = "wall"
        for p, q in ((x0, a), (b, x1)):
            if q - p > 1e-4:
                self.south(p, q, y0, top, z, reg.uv(p - ox, y0 - oy, q - ox, top - oy))
        pts = [(cx - rad * math.cos(math.pi * k / n), spring + rad * math.sin(math.pi * k / n)) for k in range(n + 1)]

        def at(x, y):
            u = reg.uv(x - ox, y - oy, x - ox, y - oy)
            return u[0], u[1]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            self.shape4([(xa, ya, z), (xb, yb, z), (xb, top, z), (xa, top, z)], [at(xa, ya), at(xb, yb), at(xb, top), at(xa, top)])
            if reveal:
                u0, v0, u1, v1 = reveal
                self.shape4([(xb, yb, z), (xa, ya, z), (xa, ya, z - back), (xb, yb, z - back)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0.6)
        if reveal:
            self.east(z - back, z, y0, spring, a, reveal, tint=0.72)
            self.west(z - back, z, y0, spring, b, reveal, tint=0.72)
        self.role = "painted"

    def hood(self, uv, cx, rad, spring, z, thick=0.16, out=0.14, n=6, drop=0.0):
        """A round moulding over an arch, standing out of the wall."""
        u0, v0, u1, v1 = uv

        def ring(r):
            return [(cx - r * math.cos(math.pi * k / n), spring + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
        lo, hi = ring(rad), ring(rad + thick)
        for k in range(n):
            f, g = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
            a, b, c, d = lo[k], lo[k + 1], hi[k + 1], hi[k]
            self.shape4([(*a, z + out), (*b, z + out), (*c, z + out), (*d, z + out)], [(f, v0), (g, v0), (g, v1), (f, v1)])
            self.shape4([(*d, z + out), (*c, z + out), (*c, z), (*d, z)], [(f, v1), (g, v1), (g, v0), (f, v0)])
            self.shape4([(*b, z + out), (*a, z + out), (*a, z), (*b, z)], [(g, v0), (f, v0), (f, v1), (g, v1)], 0.6)
        if drop:
            for s in (-1, 1):
                x = cx + s * (rad + thick / 2)
                self.box(x - thick / 2, x + thick / 2, spring - drop, spring, z, z + out, uv, "SEWD")

    # --- a corner's second front, along x = E and seen from the side street: its picture starts at the main street
    def side_facade(self, reg, z0, z1, y0, y1, x, holes=(), oz=None, oy=None, cut_y=(), tint=1.0):
        oz, oy = z1 if oz is None else oz, y0 if oy is None else oy
        for a, b, c, d in wall_pieces(z0, z1, y0, y1, holes):
            cuts = [c] + [q for q in cut_y if c + 0.05 < q < d - 0.05] + [d]
            for lo, hi in zip(cuts, cuts[1:]):
                self.east(a, b, lo, hi, x, reg.uv(oz - b, lo - oy, oz - a, hi - oy), tint=tint)

    def bay(self, way, uv, c, wide, y0, y1, at, back=0.13, reveal=None, head=None, head_high=0.26, over=0.12):
        """An upstairs window the cheap way, on the main street ("S") or the side street ("E"): the glass set back, its
        sides and head, and one flat stone over it. Its sill is a course that runs along the whole wall."""
        a, b = c - wide / 2, c + wide / 2
        was = self.role
        self.role, self.small = "painted", True
        if way == "S":
            self.south(a, b, y0, y1, at - back, uv)
        else:
            self.east(a, b, y0, y1, at - back, uv)
        if head:
            f, o = (self.south, at + 0.05) if way == "S" else (self.east, at + 0.05)
            f(a - over, b + over, y1, y1 + head_high, o, head)
            if way == "S":
                self.down(a - over, b + over, at, o, y1, head, tint=0.6)
            else:
                self.down(at, o, a - over, b + over, y1, head, tint=0.6)
        self.role = "wall"
        if way == "S":
            self.east(at - back, at, y0, y1, a, reveal, tint=0.72)
            self.west(at - back, at, y0, y1, b, reveal, tint=0.72)
            self.down(a, b, at - back, at, y1, reveal, tint=0.55)
        else:
            self.south(at - back, at, y0, y1, a, reveal, tint=0.72)
            self.north(at - back, at, y0, y1, b, reveal, tint=0.72)
            self.down(at - back, at, a, b, y1, reveal, tint=0.55)
        self.role, self.small = was, False

    def wrap(self, y0, y1, out, reg, lo=0.0, hi=None, n=(1, 1), top=True, under=True, ends=True):
        """A band round the corner: along the main street and the side street, standing `out`. n: how many times its
        picture goes along each."""
        W, E, N, S = self.W, self.E, self.N, self.S
        hi = reg.mh if hi is None else hi
        uv = reg.uv(0, lo, reg.mw, hi)
        end = reg.uv(0, lo, max(0.1, min(out, reg.mw)), hi)
        for q in range(n[0]):
            x0, x1 = W + (E - W) * q / n[0], W + (E - W) * (q + 1) / n[0]
            self.south(x0, x1 + (out if q == n[0] - 1 else 0), y0, y1, S + out, flip(uv) if q % 2 else uv)
        for q in range(n[1]):
            z0, z1 = S - (S - N) * (q + 1) / n[1], S - (S - N) * q / n[1]
            self.east(z0, z1 + (out if q == 0 else 0), y0, y1, E + out, uv if q % 2 else flip(uv))
        if ends:
            self.west(S, S + out, y0, y1, W, end)
            self.north(E, E + out, y0, y1, N, end)
        for f, y, t, want in ((self.up, y1, 1.0, top), (self.down, y0, 0.7, under)):
            if want:
                edge = reg.uv(0, hi - 0.6 * (hi - lo), reg.mw, hi) if f == self.up else uv
                f(W, E + out, S, S + out, y, edge, tint=t)
                f(E, E + out, N, S, y, edge, tint=t)

    # --- what every shop on the row has
    def party(self, high, para, cheek=3.0, brick_name="brick", coping="cream", thick=0.28, slide=0.32 * 13, front="S", sides="WE"):
        """The two blank side walls, flush, their copings, and the front's returns above the roof line."""
        W, E, N, S = self.W, self.E, self.N, self.S
        b, cop = self.p[brick_name], self.p[coping].uv()
        self.on(self.brick_role)
        for way, x, q in (("west", W, "W"), ("east", E, "E")):
            if q in sides:
                self.tiled(way, N, S, -0.10, high, x, b, slide=slide, tint=0.94)
        k = S - cheek
        if para > high + 0.01:
            for f, x in ((self.west, W), (self.east, E))[:len(sides)]:
                f(k, S, high, para, x, b.uv(0, 0.1, cheek, 0.1 + min(para - high, 2.2)), tint=0.94)
            for f, x in ((self.east, W + thick), (self.west, E - thick))[:len(sides)]:
                f(k, S - 0.28, high, para, x, b.uv(0, 0.1, cheek, 0.1 + min(para - high, 2.2)), tint=0.85)
        self.on("painted")
        for x0 in (W, E - thick)[:len(sides)]:
            self.up(x0, x0 + thick, N, k, high, cop)
            if para > high + 0.01:
                self.up(x0, x0 + thick, k, S - 0.28, para, cop)
                self.on(self.brick_role).north(x0, x0 + thick, high, para, k, b.uv(0, 0.1, thick, 0.1 + min(para - high, 2.2)))
                self.on("painted")

    def top(self, at, high, para, name="roof", brick_name="brick", thick=0.28, cells=(2, 5), coping="cream", east=None):
        """The flat roof in pieces, each turned over from the last, and the walls round it from inside."""
        W, E, N, S = self.W, self.E, self.N, self.S
        b = self.p[brick_name]
        self.on(self.brick_role)
        for f, x in ((self.east, W + thick), (self.west, E - thick)):
            hi = east if east and x > 0 else high
            f(N + thick, S - 0.28, at, hi, x, b.uv(0, 0, 12.0, min(hi - at, 2.3)), tint=0.85)
        self.south(W + thick, E - thick, at, high, N + thick, b.uv(0, 0, 7.0, min(high - at, 2.3)), tint=0.85)
        self.north(W + thick, E - thick, at, para, S - 0.28, b.uv(0, 0, E - W, min(para - at, 2.3)), tint=0.85)
        self.on("painted")
        self.up(W, E, N, N + thick, high + 0.001, self.p[coping].uv())
        nx, nz = cells
        u0, v0, u1, v1 = self.p[name].uv()
        for i in range(nx):
            for j in range(nz):
                xs = [W + thick + (E - W - 2 * thick) * q / nx for q in (i, i + 1)]
                zs = [N + thick + (S - N - thick - 0.28) * q / nz for q in (j, j + 1)]
                self.up(xs[0], xs[1], zs[0], zs[1], at, (u1 if i % 2 else u0, v1 if j % 2 else v0, u0 if i % 2 else u1, v0 if j % 2 else v1))

    def alley(self, top, door, low=(), up=(), brick_name="brick", thick=0.28, slide=0.32 * 13, floor2=4.1, tint=0.94, room=True):
        """The back: bricks, the open delivery door (middle, width, head), the windows (middle, width, sill, head, picture),
        set back a little in the ground floor, standing proud with their stones above."""
        W, E, N = self.W, self.E, self.N
        b, cream = self.p[brick_name], self.p["cream"].uv()
        dx, dw, dh = door
        cut = max([floor2] + [q[3] + 0.2 for q in low])
        gaps = [(dx, dw, 0.08, dh)] + [q[:4] for q in low]
        self.on(self.brick_role)
        for x0, x1, y0, y1 in wall_pieces(W, E, 0.08, cut, gaps):
            y, lo = y0, (y0 - 0.08) % b.mh
            while y < y1 - 1e-6:
                hi = min(b.mh, lo + y1 - y)
                self.north(x0, x1, y, y + hi - lo, N, b.uv(-x1 + 12, lo, -x0 + 12, hi), tint=tint)
                y, lo = y + hi - lo, 0.0
        self.tiled("north", W, E, cut, top, N, b, slide=slide, tint=tint, y_from=(cut - 0.08) % b.mh)
        for x, f in ((dx - dw / 2, self.east), (dx + dw / 2, self.west)):
            f(N, N + thick, 0.08, dh, x, b.uv(0, 0, 0.32, 2.2), tint=0.7)
        self.on("painted").small = True
        self.down(dx - dw / 2, dx + dw / 2, N, N + thick, dh, self.p["wood"].uv())
        self.box(dx - dw / 2 - 0.12, dx + dw / 2 + 0.12, dh, dh + 0.18, N - 0.08, N, cream, "NUDEW")
        for cx, w, y0, y1, pic in low:
            self.north(cx - w / 2, cx + w / 2, y0, y1, N + 0.12, self.p[pic].uv())
            for x, f in ((cx - w / 2, self.east), (cx + w / 2, self.west)):
                f(N, N + 0.12, y0, y1, x, cream, tint=0.6)
            self.box(cx - w / 2 - 0.08, cx + w / 2 + 0.08, y0 - 0.10, y0, N - 0.08, N, cream, "NDEW")
            self.up(cx - w / 2 - 0.08, cx + w / 2 + 0.08, N - 0.08, N + 0.12, y0, cream)
        for i, (cx, w, y0, y1, pic) in enumerate(up):
            uv = self.p[pic].uv()
            self.box(cx - w / 2, cx + w / 2, y0 - 0.12, y1 + 0.12, N - 0.08, N, cream, "NUEWD", uvs={"N": flip(uv) if i % 2 else uv})
        self.small = False

    def entry(self, left, right, back, face, high, head, d1, d2, trim, step="step", bulk=0.22, turned=(False, False), over=None, floor=True, cheek2=None, cheek1=None):
        """The way in: a shop window each side (their two ends along x), the glass that turns in between them to the door
        wall at `back`, the light over the door, the ceiling and the step."""
        a, b = left[1], right[0]
        self.on("painted")
        for (x0, x1), d, t in ((left, d1, turned[0]), (right, d2, turned[1])):
            if x1 - x0 < 0.01:                               # (a pier there, no window)
                continue
            self.south(x0, x1, 0.08, high, face, flip(d.uv()) if t else d.uv(), vs=(bulk,))
        deep = face - back
        u1, u2 = d1.uv(max(0, d1.mw - deep), 0, d1.mw, d1.mh), d2.uv(0, 0, min(deep, d2.mw), d2.mh)
        if turned[0]:
            u1 = flip(d1.uv(0, 0, min(deep, d1.mw), d1.mh))
        if turned[1]:
            u2 = flip(d2.uv(max(0, d2.mw - deep), 0, d2.mw, d2.mh))
        u1, u2 = cheek1 or u1, cheek2 or u2
        self.east(back, face, 0.08, high, a, u1, vs=(bulk,))
        self.west(back, face, 0.08, high, b, u2, vs=(bulk,))
        self.south(a, b, head, high, back, over or d1.uv(0.12, head - 0.08, min(d1.mw, 0.12 + b - a), d1.mh))
        self.down(a, b, back, face, high, trim)
        if floor:
            self.up(a, b, back, self.S, FL, self.p[step].uv())
            self.recess = (a, b, back)

    def entry_inside(self, left, right, back, front, high, top, head, x0, x1, name="inwin", lap=0.06, wood="wood", west=False):
        """The same windows from the room, and the plaster round them."""
        iw = self.p[name]
        a, b = left[1], right[0]
        self.on("room")
        if west:                                             # something that is not a window stands at its left end
            self.room_end(x0, max(left[0], x0 + 0.02), FL, high, front, way="north")
            if a - lap - left[0] > 0.05:
                self.north(left[0], a - lap, FL, high, front, iw.uv())
        else:
            self.north(x0, a - lap, FL, high, front, iw.uv())
        self.north(b + lap, right[1], FL, high, front, flip(iw.uv()))
        if x1 - right[1] > 0.05:
            self.room_end(right[1], x1, FL, high, front, way="north")
        self.room_end(x0, x1, high, top, front, way="north")
        c = min(iw.mw, front - back)
        if west and a - left[0] < 0.05:                      # (no window that side: its back is plaster)
            self.west(back, front, FL, high, a - lap, self.plaster())
        else:
            self.west(back, front, FL, high, a - lap, iw.uv(0, 0, c, iw.mh))
        self.east(back, front, FL, high, b + lap, iw.uv(0, 0, c, iw.mh))
        over = any(w["o"][1] > 1.5 and abs(w["o"][2] - back) < 0.1 for w in self.windows)       # glass over the door as well
        if not over:
            self.north(a - lap, b + lap, head, high, back - 0.08, self.plaster())
        w = self.p[wood].uv()
        self.down(a, b, back - 0.08, back, head, w)
        for p, q, x, f in ((a - lap, a, a, self.east), (b, b + lap, b, self.west)):       # the frame either side of the way in
            self.north(p, q, FL, high if over else head, back - 0.08, w)
            f(back - 0.08, back, FL, head, x, w)

    # --- shop windows of real glass: nothing here is asked for by a shop's script. With `glass` on, any face that shows a
    # display() loses its glass, any face that shows the street from indoors is left out, and open_up() makes what is behind.
    def face(self, o, du, dv, uv, us=(), vs=(), tint=1.0, role="painted"):
        if self.glass and dv[1] > 0.3 and abs(dv[0]) + abs(dv[2]) < 1e-6:
            for name, q in self.p.items():
                within, hole = name in ("inwin", "glow"), getattr(q, "opening", None)
                if not (within or hole):
                    continue
                f = q.uv()
                if min(uv[0], uv[2]) < f[0] - 0.01 or max(uv[0], uv[2]) > f[2] + 0.01 or uv[1] > f[1] + 0.01 or uv[3] < f[3] - 0.01:
                    continue
                if within:
                    self.hidden.append((np.array(o, float), np.array(du, float), dv[1], name))
                    return
                if self._cut_glass(q, f, np.array(o, float), np.array(du, float), dv[1], uv, tint, role):
                    return
                break
        super().face(o, du, dv, uv, us, vs, tint, role)

    def _cut_glass(self, q, f, o, du, high, uv, tint, role):
        long = float(np.linalg.norm(du))
        m0, m1 = [(u - f[0]) / (f[2] - f[0]) * q.mw for u in (uv[0], uv[2])]
        n0, n1 = [(v - f[1]) / (f[3] - f[1]) * q.mh for v in (uv[1], uv[3])]
        lo, hi = min(m0, m1), max(m0, m1)
        gx0, gx1, gy0, gy1 = q.opening
        a, b = gx0 if lo < gx0 - 0.02 else lo + 0.06, gx1 if hi > gx1 + 0.02 else hi - 0.06
        c, d = max(gy0, n0), min(gy1, n1)
        if b - a < 0.15 or d - c < 0.3:
            return False
        hat, out = du / long, np.cross(du, (0, 1, 0)) / long

        def at(m):
            return (m - m0) / (m1 - m0) * long

        def up(n):
            return (n - n0) / (n1 - n0) * high

        def bit(s0, s1, t0, t1, w=None):
            if s1 - s0 < 1e-4 or t1 - t0 < 1e-4:
                return
            u = [uv[0] + (uv[2] - uv[0]) * s / long for s in (s0, s1)] if w is None else [w[0], w[2]]
            v = [uv[1] + (uv[3] - uv[1]) * t / high for t in (t0, t1)]
            Skin.face(self, tuple(o + hat * s0 + np.array((0, t0, 0))), tuple(hat * (s1 - s0)), (0, t1 - t0, 0), (u[0], v[0], u[1], v[1]), tint=tint, role=role)
        sa, sb = sorted((at(a), at(b)))
        t0, t1 = up(c), up(d)
        post = q.uv(0.0, 0, 0.055, 0.1)
        low, far = lo < gx0 - 0.02, hi > gx1 + 0.02          # is the picture's own post there, or has the picture been cut short
        bit(0.0, long, 0.0, t0)
        bit(0.0, long, t1, high)
        bit(0.0, sa, t0, t1, None if (low if m0 < m1 else far) else post)
        bit(sb, long, t0, t1, None if (far if m0 < m1 else low) else post)
        bars = sorted(at(x) for x in q.bars if a + 0.08 < x < b - 0.08)
        for x in bars:
            bit(x - 0.035, x + 0.035, t0, t1)
        rails = [up(y) for y in q.rails if c + 0.05 < y < d - 0.05]
        for y in rails:
            bit(sa, sb, y - 0.05, y + 0.05)
        self.windows.append(dict(o=o, hat=hat, out=out, long=long, sa=sa, sb=sb, y0=o[1] + t0, y1=o[1] + t1, top=o[1] + high, bars=bars, rails=[o[1] + y for y in rails],
                                 head=(uv[2], uv[1] + (uv[3] - uv[1]) * t1 / high, uv[0], uv[3])))
        return True

    def open_up(self):
        """Behind the glass: the panes themselves, the frame from indoors, a shelf with a few things on it, the wall's depth, and
        plaster where there is wall between two windows."""
        if not self.windows:
            return
        self.on("room")
        x0, x1, y0, y1, z0, z1 = self.room_box
        wood, trim = self.p["wood"].uv(), self.p["trim" if "trim" in self.p else "wood"].uv()
        shelf = self.p["cream"].uv()
        count, shown = {}, 0

        def put(w, pts, uv, tint=1.0):
            """pts: (along, up, how far in)"""
            self.quad([tuple(w["o"] * (1, 0, 1) + w["hat"] * s - w["out"] * d + np.array((0, y, 0))) for s, y, d in pts], uv, tint)

        def inward(w, s0, s1, y0, y1, d, uv):
            if s1 - s0 > 1e-3 and y1 - y0 > 1e-3:
                put(w, [(s1, y0, d), (s0, y0, d), (s0, y1, d), (s1, y1, d)], uv)

        def ends(w):
            return [w["o"] * (1, 0, 1), w["o"] * (1, 0, 1) + w["hat"] * w["long"]]
        for w in self.windows:
            street = (w["out"][2] > 0.99 and self.S - w["o"][2] < 0.35) or (w["out"][0] > 0.99 and self.E - w["o"][0] < 0.35)
            deep = 0.25
            for o, du, _, _ in self.hidden:
                long = np.linalg.norm(du)
                back = float(np.dot(w["o"] - o, w["out"]))
                mid = float(np.dot(o + du / 2 - w["o"], w["hat"]))
                if abs(np.dot(du, w["hat"])) > 0.99 * long and 0 < back < 0.7 and -long / 2 < mid < w["long"] + long / 2:
                    deep = back
            L, a, b = w["long"], w["sa"], w["sb"]
            kind = ("front" if w["out"][2] > 0.99 else "side") if street else "door"
            count[kind] = count.get(kind, 0) + 1
            self.panes.append(("pane_%s_%d" % (kind, count[kind]),
                               [tuple(w["o"] * (1, 0, 1) + w["hat"] * s - w["out"] * 0.01 + np.array((0, y, 0))) for s, y in ((a, w["y0"]), (b, w["y0"]), (b, w["y1"]), (a, w["y1"]))]))
            inward(w, 0, L, w["y1"], w["top"], 0.02, w["head"])
            cuts = [0.0, a] + [v for x in w["bars"] for v in (x - 0.035, x + 0.035)] + [b, L]
            for p, e in zip(cuts[::2], cuts[1::2]):
                inward(w, p, e, w["y0"], w["y1"], 0.02, trim)
            for y in w["rails"]:
                inward(w, a, b, y - 0.05, y + 0.05, 0.021, trim)
            if not street:
                inward(w, 0, L, max(FL, w["o"][1]), w["y0"], 0.02, wood)
                continue
            far = self.sill if self.sill > deep + 0.02 else deep
            put(w, [(0, w["y0"], 0.02), (L, w["y0"], 0.02), (L, w["y0"], far), (0, w["y0"], far)], shelf)
            put(w, [(0, w["top"], deep), (L, w["top"], deep), (L, w["top"], 0.02), (0, w["top"], 0.02)], self.plaster())
            if far > deep:
                inward(w, 0, L, FL, w["y0"], far, wood)
            for s, left in ((0.0, True), (L, False)):
                here = w["o"] * (1, 0, 1) + w["hat"] * s
                if any(np.linalg.norm(here - e) < 0.12 for v in self.windows if v is not w and abs(np.dot(v["hat"], w["hat"])) < 0.99 for e in ends(v)):
                    continue
                p, e = (0.02, deep) if left else (deep, 0.02)
                put(w, [(s, w["y0"], p), (s, w["y0"], e), (s, w["top"], e), (s, w["top"], p)], self.plaster())
                if far > deep:
                    p, e = (far, deep) if left else (deep, far)
                    put(w, [(s, FL, p), (s, FL, e), (s, w["y0"], e), (s, w["y0"], p)], wood)
            for spot in (0.5,) if L < 1.6 else (0.24, 0.70) if L < 3 else (0.17, 0.44, 0.82):
                if shown >= self.show or "goods0 big" not in self.p:
                    break
                slot, gw, gh, gd = SLOTS[shown % 4]
                hw, d0, y, top, s, d1 = min(gw / 2, L * 0.36), 0.13, w["y0"], w["y0"] + gh, L * spot, 0.13 + gd
                if d1 > far:
                    continue
                g, n = self.p["goods0 " + slot], len(self.quads)
                end = g.uv(0, 0, gd, gh)
                self.small = True
                put(w, [(s - hw, y, d0), (s + hw, y, d0), (s + hw, top, d0), (s - hw, top, d0)], g.uv())
                inward(w, s - hw, s + hw, y, top, d1, g.uv())
                put(w, [(s - hw, y, d1), (s - hw, y, d0), (s - hw, top, d0), (s - hw, top, d1)], end, 0.85)
                put(w, [(s + hw, y, d0), (s + hw, y, d1), (s + hw, top, d1), (s + hw, top, d0)], end, 0.85)
                put(w, [(s - hw, top, d0), (s + hw, top, d0), (s + hw, top, d1), (s - hw, top, d1)], g.uv(0, gh - 0.08, gw, gh))
                self.small = False
                for i in range(n, len(self.quads)):          # where the other two sets have the same box
                    self.swaps[i] = [tuple(q - p for p, q in zip(g.rect[:2], self.p["goods%d %s" % (j, slot)].uv() and self.p["goods%d %s" % (j, slot)].rect[:2])) for j in (1, 2)]
                shown += 1
        for o, du, high, name in self.hidden:                # wall between two windows, or beside one
            if name == "glow":
                continue
            L = float(np.linalg.norm(du))
            hat, gaps, at = du / L, [], 0.0
            for w in self.windows:
                if np.dot(hat, w["hat"]) < -0.99 and -0.1 < np.dot(w["o"] - o, w["out"]) < 0.7:
                    gaps.append(tuple(sorted(float(np.dot(e - o, hat)) for e in ends(w))))
            for g0, g1 in sorted(gaps) + [(L, L)]:
                e = min(g0, L)
                if e - at > 0.03:
                    for lo, hi in ((o[1], 1.05), (1.05, o[1] + high)):
                        self.quad([tuple(o * (1, 0, 1) + hat * s + np.array((0, y, 0))) for s, y in ((at, lo), (e, lo), (e, hi), (at, hi))],
                                  self.plaster() if lo > 1 else self.p["room"].uv(3.0, 0, min(5.8, 3.0 + e - at), 1.05 - FL))
                at = max(at, g1)
        self.room_box = (x0 - 0.4, x1 + 0.4, y0, y1, z0, z1 + 0.4)

    def stock_wall(self, x0, x1, top, z, gx, gw, gh):
        """The end of the room the street sees, full of goods either side of its doorway."""
        q = self.p["stock"]
        for a, b in ((x0, gx - gw / 2), (gx + gw / 2, x1)):
            if b - a < 0.05:
                continue
            n = max(1, round((b - a) / q.mw))
            for i in range(n):
                uv = q.uv(0, 0, min(q.mw, (b - a) / n), q.mh)
                self.south(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, FL, top, z, flip(uv) if i % 2 else uv)
        self.room_end(gx - gw / 2, gx + gw / 2, gh, top, z)

    def partition(self, x0, x1, top, z, gap, thick=0.18, wood="wood"):
        """The stockroom wall and its open doorway (middle, width, head)."""
        gx, gw, gh = gap
        self.on("room")
        if "stock" in self.p:
            self.stock_wall(x0, x1, top, z + thick / 2, gx, gw, gh)
        else:
            self.room_end(x0, x1, FL, top, z + thick / 2, [(gx, gw, FL, gh)])
        self.room_end(x0, x1, FL, top, z - thick / 2, [(gx, gw, FL, gh)], way="north")
        w = self.p[wood].uv()
        self.east(z - thick / 2, z + thick / 2, FL, gh, gx - gw / 2, w)
        self.west(z - thick / 2, z + thick / 2, FL, gh, gx + gw / 2, w)
        self.down(gx - gw / 2, gx + gw / 2, z - thick / 2, z + thick / 2, gh, w)

    def piers(self, spans, y1, back=0.12, brick_name="brick", jamb=None):
        """Brick piers between the shop's windows, from the walk up."""
        b = self.p[brick_name]
        self.on(self.brick_role)
        for a, c in spans:
            y, lo = 0.08, 0.0
            while y < y1 - 1e-6:
                hi = min(b.mh, lo + y1 - y, 1.4 if y < 0.1 else 9)
                self.south(a, c, y, y + hi - lo, self.S, b.uv(a + 7.0, lo, c + 7.0, hi))
                y, lo = y + hi - lo, hi % b.mh
            for x, f, end in ((a, self.west, self.W), (c, self.east, self.E)):
                if abs(x - end) > 0.01:
                    f(self.S - back, self.S, 0.08, y1, x, jamb or b.uv(0, 0, 0.3, b.mh), tint=0.7)
        self.on("painted")

    def posts(self, reg, spans, y1, x0, y0=0.08, back=0.12, jamb=None):
        """Piers between the shop's windows, from the walk up, cut from the whole front's own picture (its left edge at x0)."""
        for a, c in spans:
            self.facade(reg, a, c, y0, y1, self.S, ox=x0, oy=0.08, cut_y=(1.4,))
            for x, f, end in ((a, self.west, self.W), (c, self.east, self.E)):
                if abs(x - end) > 0.01:
                    f(self.S - back, self.S, y0, y1, x, jamb or reg.uv(a - x0, y0 - 0.08, a - x0 + 0.2, y1 - 0.08), tint=0.7)

    def ground(self, step="step", rear=None):
        """The slab's edge on the street, and the alley's stoop: (x0, x1, how far out)."""
        u = self.p[step]
        self.on("painted").south(self.W, self.E, -0.45, 0.08, self.S, u.uv(0, 0, u.mw, 0.3))
        self.up(self.W, self.E, self.S - 0.20, self.S, 0.08, u.uv(0, 0, u.mw, 0.2))       # the ledge under the glass
        if rear:
            self.box(rear[0], rear[1], 0.0, 0.08, self.N - rear[2], self.N, u.uv(), "NUEW")

    def door_leaf(self, x, z0, z1, y0, y1, uv, thick=0.06, edge=None, skip=""):
        """A leaf standing open along z: both faces, the edge toward the street or the room."""
        if "E" not in skip:
            self.east(z0, z1, y0, y1, x + thick / 2, uv)
        if "W" not in skip:
            self.west(z0, z1, y0, y1, x - thick / 2, flip(uv))
        self.north(x - thick / 2, x + thick / 2, y0, y1, z0, edge or uv)
        self.south(x - thick / 2, x + thick / 2, y0, y1, z1, edge or uv)

    def room(self, x0, x1, top, z0, z1, wall="room", floor="floor", tin="tin", bay=5.88, tile=(2, 6), ceil=(2, 8), sides="WE"):
        """The room behind the shop: its long walls, floor and ceiling."""
        self.on("room")
        self.room_box = (x0, x1, 0.0, top, z0, z1)
        w, f, c = self.p[wall], self.p[floor], self.p[tin]
        n = max(1, int(round((z1 - z0) / bay)))
        for j in range(n):
            a, b = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            if "W" in sides:
                self.east(a, b, FL, top, x0, w.uv(), vs=(0.25,))
            if "E" in sides:
                self.west(a, b, FL, top, x1, flip(w.uv()), vs=(0.25,))
        for reg, (nx, nz), at, y in ((f, tile, self.up, FL), (c, ceil, self.down, top)):
            for i in range(nx):
                for j in range(nz):
                    lit = at == self.down and "lamps" in self.p and (i + j) % 2 == 0       # a second piece of ceiling, with a light painted on it
                    u0, v0, u1, v1 = (self.p["lamps"] if lit else reg).uv()
                    uv = (u1 if (i + j) % 2 else u0, v0, u0 if (i + j) % 2 else u1, v1)
                    a, b, c0, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
                    if at == self.up and self.recess:        # the doorway's own tiles lie there: no two floors in one plane
                        ra, rb, back = self.recess
                        if d > back + 0.02 and a < rb - 0.02 and b > ra + 0.02:
                            for p, q, e, g in ((a, b, c0, max(c0, back)), (a, max(a, ra), max(c0, back), d), (min(b, rb), b, max(c0, back), d)):
                                if q - p > 0.01 and g - e > 0.01:
                                    fu, fv = (uv[2] - uv[0]) / (b - a), (uv[3] - uv[1]) / (d - c0)
                                    at(p, q, e, g, y, (uv[0] + (p - a) * fu, uv[1] + (d - g) * fv, uv[0] + (q - a) * fu, uv[1] + (d - e) * fv))
                            continue
                    at(a, b, c0, d, y, uv)

    def behind(self, roof, high, para, door, low, up, floor2, leaf_x, room_top, left, right, back, shop_high, head, part, thick=0.30, cheek=3.0,
               tile=(3, 8), ceil=(3, 8), west=False, leaf="leaf"):
        """All that a row shop has behind its front: side walls, roof, alley with its open door, and the room."""
        W, E, N, S = self.W, self.E, self.N, self.S
        dx, dw, dh = door
        wood = self.p["wood"].uv()
        self.party(high, para, cheek=cheek, thick=thick)
        self.top(roof, high, para, thick=thick)
        self.alley(high, door, low=[(*q, "rear") for q in low], up=[(*q, "rear") for q in up], floor2=floor2, thick=thick)
        self.on("painted").door_leaf(leaf_x, N + thick + 0.04, N + thick + 1.26 * dw / 1.55, 0.10, dh - 0.02, self.p[leaf].uv(), edge=wood)
        self.ground(rear=(dx - dw / 2 - 0.25, dx + dw / 2 + 0.25, 0.95))
        self.up(dx - dw / 2, dx + dw / 2, N, N + thick, FL, self.p["step"].uv())
        x0, x1, z0, z1 = W + thick + 0.025, E - thick - 0.025, N + thick, S - thick
        self.room(x0, x1, room_top, z0, z1, tile=tile, ceil=ceil)
        self.room_end(x0, x1, FL, room_top, z0, [(dx, dw, FL, dh)] + [tuple(q) for q in low])
        for cx, w, a, b in low:
            self.south(cx - w / 2, cx + w / 2, a, b, z0 - 0.02, self.p["rear"].uv())
        self.entry_inside(left, right, back, z1, shop_high, room_top, head, x0, x1, west=west)
        self.partition(x0, x1, room_top, *part)
        return x0, x1, z0, z1

    def on_roof(self, x0, x1, y0, y1, z0, z1, side, top, sides="NSEW"):
        """Something solid standing on the roof."""
        self.box(x0, x1, y0, y1, z0, z1, side, sides)
        self.up(x0, x1, z0, z1, y1, top)

    def oriel(self, reg, cx, a, b, out, y0, y1, foot, crown, trim, roof, lip=0.10):
        """A window that hangs out over the walk, three-sided: a its half width at the wall, b at its front. Its picture
        `reg` is the three sides unrolled, y0 to y1; a foot tapers in below it, a small roof leans on the wall above."""
        S = self.S
        P = [(cx - a, 0.0), (cx - b, out), (cx + b, out), (cx + a, 0.0)]
        side = math.hypot(a - b, out)
        U = [0.0, side, side + 2 * b, 2 * side + 2 * b]
        F = [(cx - a * 0.72, 0.0), (cx - b * 0.66, out * 0.64), (cx + b * 0.66, out * 0.64), (cx + a * 0.72, 0.0)]
        L = [(cx - a - 0.06, 0.0), (cx - b - 0.05, out + 0.05), (cx + b + 0.05, out + 0.05), (cx + a + 0.06, 0.0)]

        def corners(uv):
            return [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
        self.on("painted").thin = False
        for i in range(3):
            (xa, za), (xb, zb) = P[i], P[i + 1]
            uv = reg.uv(U[i] * reg.mw / U[3], 0, U[i + 1] * reg.mw / U[3], reg.mh)
            self.shape4([(xa, y0, S + za), (xb, y0, S + zb), (xb, y1, S + zb), (xa, y1, S + za)], corners(uv))
            (fa, ga), (fb, gb) = F[i], F[i + 1]
            self.shape4([(fa, foot, S + ga), (fb, foot, S + gb), (xb, y0, S + zb), (xa, y0, S + za)], corners(trim), 0.85)
            (la, ma), (lb, mb) = L[i], L[i + 1]
            self.shape4([(la, y1, S + ma), (lb, y1, S + mb), (lb, y1 + lip, S + mb), (la, y1 + lip, S + ma)], corners(trim))
        self.shape4([(F[0][0], foot, S), (F[3][0], foot, S), (F[2][0], foot, S + F[2][1]), (F[1][0], foot, S + F[1][1])], corners(trim), 0.7)
        self.shape4([(L[0][0], y1, S), (L[3][0], y1, S), (L[2][0], y1, S + L[2][1]), (L[1][0], y1, S + L[1][1])], corners(trim), 0.7)
        y = y1 + lip
        l, e = (cx - a * 0.86, crown, S), (cx + a * 0.86, crown, S)
        c = corners(roof)
        self.shape4([(L[1][0], y, S + L[1][1]), (L[2][0], y, S + L[2][1]), e, l], c)
        self.shape4([(L[0][0], y, S), (L[1][0], y, S + L[1][1]), l, l], c, 0.9)
        self.shape4([(L[2][0], y, S + L[2][1]), (L[3][0], y, S), e, e], c, 0.9)

    def plaster(self):
        """A clean piece of the room's wall over its rail, for the ends of it."""
        w = self.p["room"]
        return w.uv(3.0, w.mh * 0.88, 5.6, w.mh * 0.99)

    def room_end(self, x0, x1, y0, y1, z, gaps=(), way="south"):
        """An end wall of the room or the partition, in the room's plaster over its boards."""
        w = self.p["room"]
        for a, b, c, d in wall_pieces(x0, x1, y0, y1, gaps):
            parts = [(c, min(d, 1.05)), (max(c, 1.05), d)] if c < 1.0 < d else [(c, d)]
            for lo, hi in parts:
                uv = w.uv(3.0, max(0, lo - FL), min(5.8, 3.0 + b - a), hi - FL) if hi <= 1.06 else self.plaster()
                getattr(self, way)(a, b, lo, hi, z, uv)

    def island(self, x0, x1, y1, z0, z1, side, end, top):
        """Something solid standing in the room."""
        self.box(x0, x1, 0.08, y1, z0, z1, side, "EWNS", uvs={"N": end, "S": end})
        self.up(x0, x1, z0, z1, y1, top)

    # --- shade
    def bake(self, reach=3.0, rays=96, strength=0.58, ground=(0.70, 2.6), floor=0.30):
        """One colour a corner, as the painter's own bake does it, but the walls do not feel their sills and hoods (the
        picture has that shade already, and a corner every few metres would smear it), and corners that meet agree."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        trees = []
        for all_of in (True, False):
            verts, tris = [], []
            for (pts, _, _, _), small in zip(self.quads, self.smalls):
                if small == 2 or (small and not all_of):
                    continue
                i = len(verts)
                verts += pts
                tris += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
            g = len(verts)
            verts += [(-200, -0.02, -200), (200, -0.02, -200), (200, -0.02, 200), (-200, -0.02, 200)]
            tris += [(g, g + 1, g + 2), (g, g + 2, g + 3)]
            trees.append(BVHTree.FromPolygons(verts, tris))
        rng = np.random.default_rng(3)
        ball = rng.normal(size=(rays, 3))
        ball /= np.linalg.norm(ball, axis=1)[:, None]
        got, keys = {}, []
        for number, (pts, _, tint, role) in enumerate(self.quads):
            within = self.inner is not None and number >= self.inner
            p = np.array(pts)
            n = np.cross(p[1] - p[0], p[3] - p[0])
            if np.linalg.norm(n) < 1e-9:
                n = np.cross(p[2] - p[1], p[3] - p[1])
            n /= np.linalg.norm(n) or 1
            mid = p.mean(axis=0)
            dirs = ball + n * 1.001
            dirs /= np.linalg.norm(dirs, axis=1)[:, None]
            tree = trees[1 if role == "wall" else 0]
            row = []
            for q in p:
                key = (role, within, tuple(np.round(q, 2)), tuple(np.round(n, 2)))
                to = mid - q
                far = np.linalg.norm(to) or 1
                at = q + to / far * min(0.12, far * 0.4) + n * 0.02
                hit = 0.0
                for d in dirs:
                    h = tree.ray_cast(Vector(at), Vector(d), reach)
                    if h[0] is not None:
                        hit += 1 - (h[3] / reach) ** 1.5
                a = 1 - strength * hit / rays
                lit = self.lit_inside(at) if within or not self.windows else None
                if within:
                    a = 1 - (1 - a) * 0.6                    # a lit room: its corners are not as dark as an alley's
                a *= lit if lit is not None else ground[0] + (1 - ground[0]) * float(ramp(np.float32(q[1]), 0.0, ground[1]))
                got.setdefault(key, []).append(max(a, floor))
                row.append(key)
            keys.append((row, p, n, tint))
        self.colours = []
        for row, p, n, tint in keys:
            out = []
            for key, q in zip(row, p):
                a = float(np.mean(got[key]))
                c = np.array([a ** 0.90, a ** 1.0, a ** 1.06]) * np.array(self.weather(q, n))       # shade goes warm brown, not grey
                out.append(np.clip(c * tint, 0, 1))
            self.colours.append(out)

    def lit_inside(self, q):
        if self.room_box is None:
            return None
        x0, x1, y0, y1, z0, z1 = self.room_box
        x, y, z = q
        if x0 - 0.03 < x < x1 + 0.03 and y0 < y < y1 + 0.02 and z0 - 0.03 < z < z1 + 0.05:
            return 0.96 + 0.24 * float(ramp(np.float32(z), z1 - 10.0, z1)) + 0.08 * float(ramp(np.float32(-z), -z0 - 3.0, -z0))
        return None

    def weather(self, q, n):
        """Broad weather over the party walls and the back."""
        x, y, z = q
        if abs(n[0]) > 0.9 and abs(x) > self.E - 0.02:
            a = 0.90 + 0.10 * np.sin(z * 0.45 + y * 0.6 + self.E) + 0.06 * np.sin(z * 1.3)
            return (a, a * 0.98, a * 0.95)
        return (1, 1, 1)

    # --- out
    def picture_of_front(self, px=(96, 96), top=None, wall=(1, 1, 1), way="south"):
        """The front (or the side street's front) as seen square on from far away: every face drawn into a small picture, nearest last."""
        S = self.sheet.small()
        k = 4
        w, h = px[0] * k, px[1] * k
        lo, hi = (self.W, self.E) if way == "south" else (self.N, self.S)
        img, deep = np.zeros((h, w, 3), np.float32), np.full((h, w), -1e9, np.float32)
        img[:] = rgb("#2c241d")                              # an open door: the dark of the shop
        axis = 2 if way == "south" else 0
        for (pts, uv, _, role), cc in zip(self.quads[:self.inner], self.colours):
            p = np.array(pts)
            n = np.cross(p[1] - p[0], p[3] - p[0])
            if n[axis] <= 1e-9 or abs(n[axis]) < 0.6 * np.linalg.norm(n):
                continue
            for tri in ((0, 1, 2), (0, 2, 3)):
                q = p[list(tri)]
                x = (q[:, 0] - lo) / (hi - lo) * w if way == "south" else (hi - q[:, 2]) / (hi - lo) * w
                y = (1 - q[:, 1] / top) * h
                x0, x1, y0, y1 = int(max(0, x.min())), int(min(w, math.ceil(x.max()))), int(max(0, y.min())), int(min(h, math.ceil(y.max())))
                d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
                b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
                c = 1 - a - b
                z = a * q[0, axis] + b * q[1, axis] + c * q[2, axis]
                m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (z > deep[y0:y1, x0:x1])
                if not m.any():
                    continue
                t = np.array([uv[i] for i in tri], np.float32)
                u = np.clip((a * t[0, 0] + b * t[1, 0] + c * t[2, 0]), 0, 1e9) % self.sheet.w
                v = np.clip(a * t[0, 1] + b * t[1, 1] + c * t[2, 1], 0, self.sheet.h - 1)
                col = S[v[m].astype(int), np.minimum(u[m].astype(int), self.sheet.w - 1)]
                sh = a[m][:, None] * cc[tri[0]] + b[m][:, None] * cc[tri[1]] + c[m][:, None] * cc[tri[2]]
                col = col * sh
                if role == "wall":
                    col = to_srgb(to_linear(col) * to_linear(wall))
                img[y0:y1, x0:x1][m] = col
                deep[y0:y1, x0:x1][m] = z[m]
        return img.reshape(px[1], k, px[0], k, 3).mean(axis=(1, 3))


def to_linear(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def wall_factor(p, names, colour):
    """The wall material's own colour, so that near-neutral paint averages out to `colour`."""
    size = np.array([p[n].w * p[n].h for n in names], np.float64)
    plain = (np.array([p[n].plain for n in names]) * size[:, None]).sum(axis=0) / size.sum()
    return tuple(float(v) for v in to_srgb(to_linear(rgb(colour)) / plain))


# ================================================================== glass you can see through
def glass_picture(png, px, mw, mh, seed=1, tint="#22343a", sky="#dcebec", dirt="#8d8264"):
    """What is on a pane and not behind it: a little of the glass's own colour, the sky over the roofs across the road,
    two slanting lights, dust in the corners and along the foot. Alpha 0.12 where it is cleanest, 0.32 at most. If
    art/hand/ holds a painting of the same name (1, 2 or 4 times the size, see-through parts kept), that is used."""
    r = Sheet(*px, ss=4, seed=seed).place(*px, mw, mh, name="glass")
    r.__class__, r.own = Brush, (r.X, r.Y)
    a = np.full((r.ny, r.nx, 1), 0.12, np.float32)
    c = np.empty((r.ny, r.nx, 3), np.float32)
    c[:] = rgb(tint)

    def lay(colour, m):
        nonlocal a, c
        m = np.broadcast_to(np.clip(m, 0, 1), (r.ny, r.nx))[..., None].astype(np.float32)
        out = 1 - (1 - a) * (1 - m)
        c = (c * a * (1 - m) + rgb(colour) * m) / out
        a = out
    roofs = mh * (0.60 + 0.07 * np.sign(np.sin(r.X * 2.3 + 0.8)) + 0.05 * np.sign(np.sin(r.X * 5.1)))
    lay(sky, 0.075 * ramp(r.Y, 0, mh * 0.9) * (r.Y > roofs))
    slant = r.X + r.Y * 0.6
    for at, wide, much in ((0.42, 0.13, 0.17), (0.60, 0.035, 0.13), (1.12, 0.17, 0.14), (1.32, 0.03, 0.12)):
        lay("#eef6f4", much * np.clip(1 - np.abs(slant - at * mw) / (wide * mw), 0, 1) ** 0.6)
    edge = r.edge(0, 0, mw, mh)
    lay(dirt, (1 - ramp(edge, 0.0, 0.16)) * (0.10 + 0.16 * r.noise(0.25, 0.25, 3)))
    lay(dirt, (1 - ramp(r.Y, 0.0, 0.45)) * 0.14 * r.noise(0.12, 0.3, 3))
    lay(dirt, 0.05 * (r.noise(0.5, 0.9, 3) > 0.62))
    a = np.minimum(a, 0.32)
    out = np.concatenate([c, a], axis=2).reshape(px[1], 4, px[0], 4, 4).mean(axis=(1, 3))
    out = np.round(np.clip(out, 0, 1) * 255).astype(np.uint8)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    raw = b"".join(b"\0" + row.tobytes() for row in out)
    with open(png, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", *px, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    hand = op.hand_path(png)
    if os.path.exists(hand):
        with open(hand, "rb") as f:
            w, h = struct.unpack(">II", f.read(24)[16:])
        if (w, h) not in [(px[0] * n, px[1] * n) for n in (1, 2, 4)]:
            raise SystemExit("STOPPED: art/hand/%s is %d x %d pixels, not 1, 2 or 4 times %d x %d" % (os.path.basename(hand), w, h, *px))
        print("OC_BUILD   painted by hand: art/hand/%s" % os.path.basename(hand))
        return hand
    return png


PANE = os.path.join(ART, "data", "kit_shopfront_pane.png")      # one picture of glass for every shop, so the game can share it
PANE_WIDE = 3.6


def glass_make(k):
    """Every pane of k.panes in one mesh of one surface, "glass", its material "glass_clear"; and an empty for each pane
    with the pane's name, at its middle, as wide and high as its scale says and facing out along its own z, so that one can
    be found and broken. The panes' triangles stand in the mesh two by two in the same order."""
    import bpy
    glass_picture(PANE, (256, 128), PANE_WIDE, 2.13, seed=1903)
    verts, faces, uvs = [], [], []
    for i, (name, pts) in enumerate(k.panes):
        p = np.array(pts)
        wide, high, mid = float(np.linalg.norm(p[1] - p[0])), float(p[2][1] - p[1][1]), p.mean(axis=0)
        verts += [(x, -z, y) for x, y, z in pts]
        faces.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
        u = min(1.0, wide / PANE_WIDE)
        u = (1 - u, 1.0) if i % 2 else (0.0, u)
        uvs += [(u[0], 0), (u[1], 0), (u[1], 1), (u[0], 1)]
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = (mid[0], -mid[2], mid[1])
        e.rotation_euler[2] = math.atan2(-(p[1][2] - p[0][2]), p[1][0] - p[0][0])
        e.scale = (wide, 1.0, high)
    mesh = bpy.data.meshes.new("glass")
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for i, u in enumerate(uvs):
        layer.data[i].uv = u
    mesh.update()
    obj = bpy.data.objects.new("glass", mesh)
    bpy.context.scene.collection.objects.link(obj)
    m = bpy.data.materials.new("glass_clear")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = 0.25, 0.0
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    hand = op.hand_path(PANE)
    t.image = bpy.data.images.load(hand if os.path.exists(hand) else PANE)
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    mesh.materials.append(m)
    return obj


def more_goods(k, obj):
    """The room's second and third UVs: the same everywhere, but the things in the windows show the other two sets."""
    base = [tuple(d.uv) for d in obj.data.uv_layers[0].data]
    for j in (0, 1):
        layer = obj.data.uv_layers.new(name="goods_%d" % (j + 2))
        for i, u in enumerate(base):
            to = k.swaps.get(k.inner + i // 6)
            layer.data[i].uv = (u[0] + to[j][0] / k.sheet.w, u[1] - to[j][1] / k.sheet.h) if to else u


# ================================================================== the file
def clean():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ring(k, cx, cz, rows, angles, uv, tint=1.0, role="painted", turn=False):
    """Something round about (cx, cz): rows = (radius, height) going up, angles in degrees (0 east, 90 south), one flat face
    between each two. uv: one picture round the whole of it, or with turn the same picture on every face."""
    u0, v0, u1, v1 = uv
    angles = sorted(angles, reverse=True)                    # left to right as seen from outside
    hs = [0.0]
    for (r0, y0), (r1, y1) in zip(rows, rows[1:]):
        hs.append(hs[-1] + math.hypot(r1 - r0, y1 - y0))
    n = len(angles) - 1
    for i in range(n):
        p = [(math.cos(math.radians(q)), math.sin(math.radians(q))) for q in (angles[i], angles[i + 1])]
        a, b = (u0, u1) if turn else (u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n)
        for ((r0, y0), (r1, y1)), h0, h1 in zip(zip(rows, rows[1:]), hs, hs[1:]):
            va, vb = v0 + (v1 - v0) * h0 / hs[-1], v0 + (v1 - v0) * h1 / hs[-1]
            pts = [(cx + p[0][0] * r0, y0, cz + p[0][1] * r0), (cx + p[1][0] * r0, y0, cz + p[1][1] * r0),
                   (cx + p[1][0] * r1, y1, cz + p[1][1] * r1), (cx + p[0][0] * r1, y1, cz + p[0][1] * r1)]
            k.quad_uv(pts, [(a, va), (b, va), (b, vb), (a, vb)], tint, role)


def turn_over(k):
    """The same building with its side street on the other side: every face changes over, picture and shade and all."""
    k.quads = [([(-p[0], p[1], p[2]) for p in (pts[1], pts[0], pts[3], pts[2])], [uv[1], uv[0], uv[3], uv[2]], tint, role) for pts, uv, tint, role in k.quads]
    k.colours = [[c[1], c[0], c[3], c[2]] for c in k.colours]
    if hasattr(k, "panes"):
        k.panes = [(name, [(-p[0], p[1], p[2]) for p in (q[1], q[0], q[3], q[2])]) for name, q in k.panes]


def far_shop(k, name, high, para, wall, notes, faces=1, crest=None, jut=0.35, lip=0.5, size=(384, 128), roof_name="roof", tops=None, mirror=False, dome=None, roof=None):
    """The same building from the end of the street: pictures of its own front, back and side on a plain box, the wall
    that stands up in front and the cornice as boxes of their own (a middle-of-the-lot tier, as the painter's far_model
    has, would lift the whole roof). faces: 2 for a corner, whose side street has a picture of its own.
    roof: the height of the near shop's roof, where its walls stand up above it (without it the roof is at their top)."""
    W, E, N, S = k.W, k.E, k.N, k.S
    sides = 0.42 if faces == 2 else 0.46                     # how much of the image the front has; the rest go narrower
    g, plain = op.GUTTER, 16                                 # four pieces side by side: front, back, side, and a strip of plain colours
    ppm = min((size[1] - 2 * g) / para, (size[0] - 8 * g - plain) * sides / (E - W))
    h, w, d = int(para * ppm), int((E - W) * ppm), int(k.deep * ppm)
    room = size[0] - 8 * g - plain - w - 24                  # (each piece is kept on a multiple of 8)

    def thin(a, n):
        """A picture squeezed to n pixels across."""
        c = np.concatenate([np.zeros((h, 1, 3), np.float64), np.cumsum(a, axis=1, dtype=np.float64)], axis=1)
        e = np.linspace(0, a.shape[1], n + 1)
        i = np.floor(e).astype(int).clip(0, a.shape[1] - 1)
        at = c[:, i] + (c[:, i + 1] - c[:, i]) * (e - i)[None, :, None]
        return ((at[:, 1:] - at[:, :-1]) / (a.shape[1] / n)).astype(np.float32)
    tinted = [[c * wall for c in cc] if q[3] == "wall" else cc for q, cc in zip(k.quads, k.colours)]
    was, k.colours = k.colours, tinted
    small = k.sheet.small()
    back = thin(op.elevation(k, small, "N", (E - W) / 2, para, ppm, w, h), int(room * (0.35 if faces == 2 else 0.5)))
    west = op.elevation(k, small, "W", k.deep / 2, para, ppm, d, h)
    k.colours = was
    front = k.picture_of_front((w, h), para, wall)
    pics = [front, back, thin(k.picture_of_front((d, h), para, wall, "east") if faces == 2 else west, room - back.shape[1])]
    s = Sheet(*size, ss=1, base="#6b665c")

    def put(px, name):
        q = s.place(px.shape[1], px.shape[0], px.shape[1], px.shape[0], name=name)
        q.px[:] = px
        return q
    pics = [put(q, n) for q, n in zip(pics, ("front", "back", "side"))]
    rect = k.p[roof_name].rect
    tar = small[rect[1]:rect[1] + rect[3], rect[0]:rect[0] + rect[2]]
    n = max(28, (h // 4) // 4 * 4)                           # a strip of four: roof, dome, trim, side wall
    strip = np.empty((4 * n, plain, 3), np.float32)
    strip[:n] = tar[np.linspace(0, tar.shape[0] - 1, n).astype(int)][:, np.linspace(0, tar.shape[1] - 1, plain).astype(int)]
    strip[n:2 * n] = rgb(dome[2]) if dome else tar.mean(axis=(0, 1))
    y = int(h * lip / para)
    strip[2 * n:3 * n] = front[max(0, y - 1):y + 2].mean(axis=(0, 1))
    strip[3 * n:] = west[: max(4, h // 3)].mean(axis=(0, 1))
    strip = put(strip, "plain")
    png = os.path.join(ROOT, ".test", name + "_sheet.png")
    s.save(png)
    if hasattr(k.sheet, "lit"):
        write_lit(name, size, far_lit(k, k.sheet.lit, para, [("south", pics[0].rect)] + ([("east", pics[2].rect)] if faces == 2 else [])))
    at = [q.uv() for q in pics]

    def colour(i):
        """One of the strip's four, kept 4 pixels off the next."""
        x, y = strip.rect[:2]
        return (x + 0.5, y + (i + 1) * n - 4, x + plain - 0.5, y + i * n + 4)
    m = Skin(s)
    roof_, dome_, trim_, side_ = (colour(i) for i in range(4))

    def part(uv, y0, y1):
        return (uv[0], uv[1] + (uv[3] - uv[1]) * y0 / para, uv[2], uv[1] + (uv[3] - uv[1]) * y1 / para)
    m.south(W, E, 0, para, S, at[0])
    m.north(W, E, 0, high, N, part(at[1], 0, high))
    m.west(N, S, 0, high, W, part(flip(at[2]) if faces == 2 else at[2], 0, high) if faces == 1 else side_)
    if faces == 2:
        m.east(N, S, 0, para, E, at[2])
    else:
        m.east(N, S, 0, high, E, part(flip(at[2]), 0, high))
    at_roof = high if roof is None else roof
    m.up(W, E, N, S - 0.3, at_roof, roof_)
    if para > high + 0.05:
        m.box(W, E, at_roof, para, S - 0.3, S, side_, "NEWU")
        if faces == 2:
            m.box(E - 0.3, E, at_roof, para, N, S - 0.3, side_, "WNU")
    if high > at_roof + 0.05:                                # the walls round the roof, seen from inside it
        m.box(W, W + 0.3, at_roof, high, N, S - 0.3, side_, "EU")
        m.box(E - 0.3, E, at_roof, high, N, S - 0.3, side_, "WU")
        m.box(W + 0.3, E - 0.3, at_roof, high, N, N + 0.3, side_, "SU")
    if jut:
        m.box(W, E, para - 0.38, para, S, S + jut, trim_, "SUDEW")
        if faces == 2:
            m.box(E, E + jut, para - 0.38, para, N, S + jut, trim_, "EUDNS")
    for c in crest or ():                                    # z measured from the front wall
        m.box(c[0], c[1], c[2], c[3], S + c[4], S + c[5], trim_, "SNUEW")
    if tops:
        tops(m, k, trim_)
    m.colours = [[np.ones(3)] * 4 for _ in m.quads]          # the shade is in the pictures already
    if dome:                                                 # (its middle x, z from the front wall, colour, ((radius, height), ...))
        ring(m, dome[0], S + dome[1], dome[3], [45 * i for i in range(9)], dome_)
    if mirror:
        turn_over(m)
    clean()
    m.make(name, png)
    return op.export_painted(name, ROOT, notes)


# ================================================================== pictures
def look(names, eye, target, fov, path, size=(800, 900), places=None, words=()):
    """A picture in the look test's daylight (art/look_test.py): models at (x, z of their middle)."""
    import bpy
    import look_test as lt
    import oc_build as oc
    oc.reset()
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 16
    lt.W, lt.H = size
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = size[0], size[1], 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    lt.light()
    for m in lt.street().values():
        lt.haze(m)
    for name, at in zip(names, places):
        before = set(bpy.data.objects)
        lt.load(name, at)
        if len(at) > 2:
            for o in set(bpy.data.objects) - before:
                if o.parent is None:
                    o.rotation_mode = "XYZ"
                    o.rotation_euler[2] += math.radians(at[2])
    for text, at in words:
        lt.stroke_name(at)
    lt.camera(eye, target, fov)
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def pictures(name, deep, high, wide, which=("front", "back"), side=0):
    """art/data/<name>_front.png from across the road, _back.png from the alley's corner. side: which way a corner's side
    street is (1 east, -1 west), to stand where both fronts show. The see-through version has a picture of its front alone."""
    d = os.path.join(ART, "data")
    s = side or -1
    if not name.endswith("_glass"):
        if True in KINDS and os.path.exists(os.path.join(ROOT, "mods", "base", "models", name + "_glass.glb")):
            pictures(name + "_glass", deep, high, wide, [w for w in which if w != "back"], side)
        if False not in KINDS:
            return
    if "front" in which:
        if side:
            look([name], (s * wide * 1.55, 1.7, 17.5), (s * 0.6, high * 0.43, -4.0), 54, os.path.join(d, name + "_front.png"), places=[(0.0, -deep / 2)])
        else:
            look([name], (-wide * 0.95, 1.7, 17.5), (-0.3, high * 0.44, 0.0), 39 if high < 11 else 50, os.path.join(d, name + "_front.png"), places=[(0.0, -deep / 2)])
    if "back" in which:
        look([name], (-s * wide * 1.5, high * 1.3, -deep - 17.0), (0.0, high * 0.40, -deep * 0.72), 50, os.path.join(d, name + "_back.png"), places=[(0.0, -deep / 2)])
    if "in" in which:                                        # to look at while working; not kept
        look([name], (which[-1], 1.7, 3.6), (which[-1], 1.9, -4.0), 68, os.path.join(ROOT, ".test", name + "_in.png"), places=[(0.0, -deep / 2)])


def fill_in(solid, x0, x1, y0, y1, thick):
    """Adds a box to the solid in the back wall: a doorway that is shut."""
    import bmesh
    import mathutils
    n = max(v.co.y for v in solid.data.vertices if v.co.z > 1.0)      # the back wall's outside
    b = bmesh.new()
    b.from_mesh(solid.data)
    bmesh.ops.create_cube(b, size=1.0, matrix=mathutils.Matrix.Translation(((x0 + x1) / 2, n - thick / 2, (y0 + y1) / 2)) @ mathutils.Matrix.Diagonal((x1 - x0, thick, y1 - y0, 1)))
    b.to_mesh(solid.data)
    b.free()


def plug(solid, x0, x1, y0, y1, z0, z1):
    """Adds a box anywhere to the solid, in the game's own directions: a gap in the old wall that nobody meant."""
    import bmesh
    import mathutils
    b = bmesh.new()
    b.from_mesh(solid.data)
    bmesh.ops.create_cube(b, size=1.0, matrix=mathutils.Matrix.Translation(((x0 + x1) / 2, -(z0 + z1) / 2, (y0 + y1) / 2)) @ mathutils.Matrix.Diagonal((x1 - x0, z1 - z0, y1 - y0, 1)))
    b.to_mesh(solid.data)
    b.free()


NOW_GLASS = False                                            # what the next Front is


def roof_level(faces, low=3.0):
    """The highest flat level that covers a good part of the plan: faces is [(height, area)] of what looks straight up."""
    sums = {}
    for y, area in faces:
        if y > low:
            sums[round(y, 2)] = sums.get(round(y, 2), 0.0) + area
    big = max(sums.values(), default=0.0)
    return max((y for y, area in sums.items() if area > 0.5 * big), default=None)


def under(solid, x, y, z):
    """Is there a flat face of the solid at height z (within 3 cm) over the point (x, y), in Blender's own axes."""
    for q in solid.data.polygons:
        if q.normal.z < 0.99:
            continue
        v = [solid.data.vertices[i].co for i in q.vertices]
        if abs(v[0].z - z) > 0.03:
            continue
        side = [(v[i].x - v[i - 1].x) * (y - v[i - 1].y) - (v[i].y - v[i - 1].y) * (x - v[i - 1].x) for i in range(len(v))]
        if min(side) >= -1e-4 or max(side) <= 1e-4:
            return True
    return False


def level_with(k, solid, name, mirror=False):
    """The roof that is seen must lie on the solid's, or people stand over it or sink in it (2026-12-23: five shops drew
    theirs 12 cm low, at the middle of the old model's roof slab instead of its top)."""
    drawn = []
    for pts, _uv, _tint, _role in k.quads:
        ys = [q[1] for q in pts]
        if max(ys) - min(ys) < 0.001:
            area = 0.5 * sum(pts[i][2] * pts[(i + 1) % 4][0] - pts[(i + 1) % 4][2] * pts[i][0] for i in range(4))
            if area > 0:
                drawn.append((ys[0], area))
    below = [(sum(solid.data.vertices[v].co.z for v in q.vertices) / len(q.vertices), q.area) for q in solid.data.polygons if q.normal.z > 0.99]
    seen, stood = roof_level(drawn), roof_level(below)
    if seen is None or stood is None or abs(seen - stood) > 0.03:
        raise SystemExit("%s: its roof is drawn at %s m and its solid is at %s m. Draw it on the solid." % (name, seen, stood))
    # One height for the whole roof passes a roof with 4 panels of 10 sunk (Codex, 493aa2102): so each flat piece drawn
    # about the roof's height, inside the walls, has a flat face of the solid under its middle too. (What juts out past
    # them, a cornice's top, is not asked about.)
    bare = []
    for pts, _uv, _tint, _role in k.quads:
        ys = [q[1] for q in pts]
        if max(ys) - min(ys) > 0.001 or not stood - 0.5 < ys[0] < stood + 0.3:
            continue
        area = 0.5 * sum(pts[i][2] * pts[(i + 1) % 4][0] - pts[(i + 1) % 4][2] * pts[i][0] for i in range(4))
        x, z = sum(q[0] for q in pts) / 4.0, sum(q[2] for q in pts) / 4.0
        if area > 0.25 and k.W < x < k.E and k.N < z < k.S and not under(solid, -x if mirror else x, -z, ys[0]):
            bare.append((round(x, 2), round(ys[0], 2), round(z, 2), round(area, 2)))
    if bare:
        raise SystemExit("%s: %d flat piece(s) drawn about its roof's height with no solid there, (x, y, z, m2): %s" % (name, len(bare), bare[:6]))


def build_set(base, depths, paint, shape, wall, wall_names, high, para, notes, strength=0.58, far=None, tail="", mirror=False, west=False, block=None, own=None, plugs=(), usual=30):
    """Everything one front is: for each depth the shop and its far version, painted and see-through (KINDS).
    west: the old model has its side street on the west already: the shape is made the first way round and turned over, the
    solid is left as it is. block: (x0, x1, y0, y1, thick), a doorway in the back wall that is shut, in the solid too.
    own: the image's name, where one depth has a painting of its own. usual: the depth that is not in the name. plugs: boxes added to the solid (plug())."""
    global NOW_GLASS
    name0 = own or base + tail + "_painted"
    png = os.path.join(ART, "data", name0 + "_sheet.png")
    p, sheet = paint()
    sheet.save(png)
    factor = wall_factor(p, wall_names, wall)
    windows = any(getattr(q, "opening", None) for q in p.values()) and "inwin" in p or "glow" in p
    for turn, deep in enumerate(depths):
        seen = None
        for glass in KINDS:
            if glass and not windows:
                continue
            clean()
            old = importlib.import_module(base)
            old.WZ, old.N, old.S = float(deep), -deep / 2.0, deep / 2.0
            name = "%s%s%s_painted%s" % (base, tail, "" if deep == usual else "_%d" % deep, "_glass" if glass else "")
            solid = borrow_solid(old, name)
            if mirror and not west:
                import mathutils
                solid.data.transform(mathutils.Matrix.Scale(-1, 4, (1, 0, 0)))
                solid.data.flip_normals()
            if block:
                fill_in(solid, *block)
            for q in plugs:
                plug(solid, *q)
            NOW_GLASS = glass
            k = shape(sheet, p, name, deep, turn)
            level_with(k, solid, name, mirror)
            if glass:
                k.open_up()
            k.bake(strength=strength)
            if not glass:
                seen = copy.copy(k)                          # the far version, always painted, is made the first way round, then turned too
            elif seen is None:
                NOW_GLASS = False
                seen = shape(sheet, p, name, deep, turn)
                seen.bake(strength=strength)
            if mirror:
                turn_over(k)
            inner = len(k.quads) if k.inner is None else k.inner
            k.make(name, png, tints={"wall": factor}, part="outside")
            say = notes + " %d m deep. Same solid as %s%s." % (deep, base, ", its back door shut" if block else ", a gap in its side wall closed" if plugs else "")
            if inner < len(k.quads):
                room = k.make("inside", png, part="inside")
                if k.panes and k.swaps:
                    more_goods(k, room)
            if k.panes:
                glass_make(k)
                say += " Its shop windows are see-through: `glass` is one surface, `glass_clear`, with an empty at each pane (pane_*); show `inside` whenever this model is shown."
                if k.swaps:
                    first = next(i for i, w in enumerate(SETS) if w == getattr(sheet, "goods", SETS)[0])
                    say += " Window goods: UV %s, UV2 %s, third UV %s." % tuple(SETS[(first + i) % 3] for i in range(3))
            solid.name = "solid-colonly"
            op.export_painted(name, ROOT, say)
            write_lit(name, (sheet.w, sheet.h), *lit_of(p, sheet, glass))
            print("OC_BUILD   outside %d, inside %d, glass %d" % (2 * inner, 2 * (len(k.quads) - inner), 2 * len(k.panes)))
            far_shop(copy.copy(seen), name + "_far", high, para, factor, "Far version of %s." % name, mirror=mirror, **(far or {}))
    NOW_GLASS = False
    return name0
