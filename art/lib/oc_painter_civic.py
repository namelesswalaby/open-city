"""Painted schools, halls and corner shops: what oc_painter.py (which this stands on, unchanged) does not have.

`Civic` is an oc_game.Build whose shapes come out painted. A script says how each role is painted, builds with the same
box / beam / slab / lathe calls as an unpainted model, and puts pictures (windows, doors, signs) in its walls:

    b = Civic(NAME, Sheet(1024, 1280, seed=1894), rooms=[(x0, x1, y0, y1, z0, z1)])     # indoors: a part of its own, hidden far off
    brick = b.piece(31, 4.4, 33, wrap=True); op.brick(brick, "wall")       # paint every piece before the first shape
    b.paint("brick", brick, "strip", role="wall")                  # goes round and round; tinted by the game
    b.paint("iron", b.plain("#2a2d30"), "fit")                     # stretched over each face, never cut
    w = outer_window(b, 1.4, 2.5, 2, 3, arch=True)                 # a picture of a window
    b.wall("x", 9.0, -24, 12, 0, 4.4, out=1, face="brick", line="plaster", gaps=[(u, 1.4, 1.1, 3.6, w), (0, 2.4, 0, 3)])
    b.finish(notes, tints={"wall": "#7a4a42"}, shots=..., far=function)

Walls are drawn as their two faces with the windows let in as pictures, never as boxes; faces buried in something else or
lying on the ground are left out; what is long is cut only where its strip ends. The solid shape is made by the same calls.
"""
import json
import math
import os
import sys

import numpy as np

import oc_painter as op
from oc_painter import mix, ramp, rgb
from oc_game import Build, bl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WAYS = {"s": (0, 0, 1), "n": (0, 0, -1), "e": (1, 0, 0), "w": (-1, 0, 0), "u": (0, 1, 0), "d": (0, -1, 0)}


# ---------------------------------------------------------------- paints
def boards(r, colour="#9a7146", width=0.14, upright=False, gap=0.45, vary=0.05, long=2.6):
    """Floor boards, matchboard or decking: each board its own tone, butt joints, wear."""
    if upright:
        r.fill(colour)
        i = np.floor(r.X / width + 1e-4).astype(int)
        n = max(1, int(round(r.mw / width)))
        tone = 1 + r.rng.normal(0, vary, n + 2).astype(np.float32)
        r.px[:] = np.clip(r.px * np.broadcast_to(tone[i % n], (r.ny, r.nx))[..., None], 0, 1)
        f = r.X / width - i
        r.shade(np.broadcast_to((f < 0.12) * 1.0, (r.ny, r.nx)), "#2c1a10", gap)
        r.light(np.broadcast_to(((f > 0.12) & (f < 0.24)) * 1.0, (r.ny, r.nx)), "#fff0d0", 0.10)
        r.mottle(0.10, 1.6, 0.05)
        return
    c = rgb(colour)
    w = r.mw / max(1, round(r.mw / long))
    r.blocks(colour, w, width, 0.008, c * 0.45, vary=vary, offset=0.37, tints=(c * 0.91, np.clip(c * 1.07, 0, 1)), chance=0.5)
    f = (r.Y / width) % 1.0
    r.shade(np.broadcast_to((f < 0.10) * 1.0, (r.ny, r.nx)), "#2c1a10", gap)
    r.mottle(1.4, 0.10, 0.06)
    r.mottle(1.8, 1.2, 0.06)


def tiles(r, a="#cfc8b4", b="#a59b86", size=0.4, joint=0.012, dark="#6e675c", worn=0.3):
    """A floor of square tiles in two tones."""
    i, j = np.floor(r.X / size).astype(int), np.floor(r.Y / size).astype(int)
    n = max(2, int(round(r.mw / size)))
    m = ((i % n + j) % 2)[..., None]
    r.px[:] = rgb(a) * (1 - m) + rgb(b) * m
    t = 1 + r.rng.normal(0, 0.035, (int(r.mh / size) + 2, n)).astype(np.float32)
    r.px[:] = np.clip(r.px * t[j, i % n][..., None], 0, 1)
    fx, fy = r.X / size - i, r.Y / size - j
    r.shade(((fx < joint / size) | (fy < joint / size)) * 1.0, dark, 0.6)
    r.mottle(1.5, 1.1, 0.07)
    r.shade(r.noise(1.2, 0.9) ** 2, op.STAIN, worn)


def ground(r, colour="#5a5a58", crack=True, joint=0.0):
    """Asphalt or poured concrete: patches, old water marks, cracks. joint: slabs that long."""
    r.fill(colour)
    r.mottle(2.2, 1.0, 0.12)
    r.mottle(0.10, 0.10, 0.06)
    r.shade(r.noise(1.6, 0.8) ** 2, op.STAIN, 0.22)
    if crack:
        for _ in range(int(r.mw * r.mh / 14) + 1):
            x, y = r.rng.uniform(0, r.mw * 0.9), r.rng.uniform(0.1, 0.9) * r.mh
            for _k in range(5):
                a, c = x + r.rng.uniform(0.1, 0.5), y + r.rng.uniform(-0.25, 0.25)
                r.shade(r.line(x, y, a, c, 0.035, 0.015), "#2a2624", 0.55)
                x, y = a, c
    if joint:
        n = max(1, round(r.mw / joint))
        for k in range(n):
            r.shade(r.box(k * r.mw / n, 0, k * r.mw / n + 0.045, r.mh), "#3a342e", 0.6)
        r.shade(r.box(0, 0, r.mw, 0.05), "#3a342e", 0.5)


def felt(r, colour="#5d5c59", lap=1.0):
    """A flat roof: grey felt gone pale, faint laps, patches of tar, where the puddles dry."""
    r.fill(colour)
    r.mottle(0.06, 0.06, 0.14)
    r.mottle(2.6, 1.5, 0.15)
    r.shade((r.Y / lap) % 1.0 < 0.03 / lap, op.NIGHT, 0.35)
    r.light(((r.Y / lap) % 1.0 > 0.04) & ((r.Y / lap) % 1.0 < 0.10), "#ffffff", 0.08)
    r.fill("#3a3937", ramp(r.noise(1.1, 0.5, 3), 0.70, 0.76), 0.55)
    r.fill("#8d8a80", ramp(r.noise(1.9, 0.9, 3), 0.62, 0.9), 0.35)


def slate(r, colour="#596070", row=0.24, tab=0.32, moss=0.22):
    """Slates: small, each its own blue, grey or plum; a few slipped and pale."""
    c = rgb(colour)
    r.blocks(colour, tab, row, 0.014, c * 0.5, vary=0.07, tints=(c * np.array([0.86, 0.88, 0.95], np.float32), c * np.array([1.16, 1.12, 1.08], np.float32),
             c * np.array([1.10, 0.98, 1.0], np.float32)), chance=0.55)
    f = (r.Y / row) % 1.0
    r.shade(np.broadcast_to((f < 0.15) * 1.0, (r.ny, r.nx)), op.NIGHT, 0.55)
    r.light(np.broadcast_to(((f > 0.15) & (f < 0.27)) * 1.0, (r.ny, r.nx)), "#f4f0e8", 0.10)
    r.mottle(1.6, 1.8, 0.11)
    r.fill("#667044", (r.noise(0.6, 0.4) > 0.68) * 1.0, moss)


def seamed(r, colour="#6fa08c", every=0.5, streaks=8, stain="#4a5a4e"):
    """Sheet metal with standing seams that run up the slope."""
    r.fill(colour)
    r.mottle(0.9, 2.0, 0.10)
    n = max(1, int(round(r.mw / every)))
    for k in range(n):
        x = k * r.mw / n
        r.shade(r.box(x + 0.03, 0, x + 0.08, r.mh), "#2a3030", 0.5)
        r.light(r.box(x, 0, x + 0.03, r.mh), "#ffffff", 0.35)
    for _ in range(streaks):
        r.drip(r.rng.uniform(0, r.mw), r.mh, r.rng.uniform(0.4, 1.0) * r.mh, r.rng.uniform(0.05, 0.16), stain, r.rng.uniform(0.15, 0.4))


def concrete(r, colour=None, boarded=0.0, lift=0.0):
    """Poured concrete. boarded: the width of the shutter boards whose grain it kept. lift: a joint every so high."""
    base, stray = op._wall(colour, "#aaa598")
    r.fill(base)
    if boarded:
        i = np.floor(r.Y / boarded).astype(int)
        t = 1 + r.rng.normal(0, 0.035, int(r.mh / boarded) + 2).astype(np.float32)
        r.px[:] = np.clip(r.px * np.broadcast_to(t[i], (r.ny, r.nx))[..., None], 0, 1)
        r.shade(np.broadcast_to(((r.Y / boarded - i) < 0.12) * 1.0, (r.ny, r.nx)), op.SOOT, 0.3)
        r.mottle(1.6, 0.05, 0.05)
    r.mottle(1.3, 0.9, 0.07, warm=stray == 1)
    if lift:
        for y in np.arange(lift, r.mh, lift):
            r.shade(r.box(0, y - 0.03, r.mw, y), op.SOOT, 0.5)
    for _ in range(int(r.mw)):
        r.drip(r.rng.uniform(0, r.mw), r.mh, r.rng.uniform(0.3, 0.9) * r.mh, r.rng.uniform(0.05, 0.14), "#6f675c", r.rng.uniform(0.12, 0.32))


def tables(b, wood, leg, px=26):
    """The three pictures Civic.table_at wants."""
    a, c, t = b.piece(2.0, 0.75, px, name="table side"), b.piece(0.8, 0.75, px, name="table end"), b.piece(2.0, 0.8, px, name="table top")
    leggy(a, wood, leg, 0.14, 0.05)
    leggy(c, wood, leg, 0.14, 0.12)
    boards(t, wood, 0.2, gap=0.2, vary=0.03)
    t.raised(0, 0, t.mw, t.mh, 0.02)
    return a, c, t


def lined(r, low="#6f8070", high="#e4dcc6", at=1.15, matchboard=True, rail="#5b4632", top="#cfc4a8", skirting="#4a382a"):
    """An inside wall, floor to ceiling: painted boards (or gloss paint) to the elbow, a rail, plaster over, a skirting."""
    op.plaster(r, high)
    m = r.box(0, 0, r.mw, at)
    r.fill(low, m)
    if matchboard:
        n = int(round(r.mw / 0.14))
        f = (r.X / (r.mw / n)) % 1.0
        r.shade(m * (f < 0.16), "#20180f", 0.35)
        r.light(m * ((f > 0.16) & (f < 0.30)), "#ffffff", 0.08)
    r.shade(m * r.noise(1.3, 0.5) ** 2, "#4a3c2c", 0.45)
    if rail:
        r.fill(rail, r.box(0, at - 0.05, r.mw, at + 0.06))
        r.light(r.box(0, at + 0.02, r.mw, at + 0.05), "#fff0d0", 0.35)
        r.shade(r.box(0, at - 0.12, r.mw, at - 0.05), op.NIGHT, 0.4)
    r.fill(skirting, r.box(0, 0, r.mw, 0.16))
    r.light(r.box(0, 0.13, r.mw, 0.16), "#fff0d0", 0.25)
    if top:
        r.fill(top, r.box(0, r.mh - 0.10, r.mw, r.mh))
        r.shade(r.box(0, r.mh - 0.15, r.mw, r.mh - 0.10), op.STAIN, 0.4)
    for _ in range(int(r.mw / 1.5)):                                    # scuffs, tape marks
        x, y = r.rng.uniform(0, r.mw), r.rng.uniform(0.2, 0.9)
        r.shade(r.line(x, y, x + r.rng.uniform(0.1, 0.5), y + r.rng.uniform(-0.05, 0.05), 0.02, 0.01), "#2a2018", 0.4)


def rock(r, colour="#a79c88", h=0.33, w=0.62):
    """Rock-faced stone: every block lit at its top edge and dark at its foot."""
    c = rgb(colour)
    r.blocks(colour, w, h, 0.030, c * 0.55, vary=0.06, offset=0.43, tints=(c * 0.88, c * np.array([1.07, 1.05, 1.0], np.float32), c * np.array([0.98, 0.93, 0.86], np.float32)),
             chance=0.6, lip=0.10)
    r.mottle(0.20, 0.13, 0.12)
    r.mottle(1.6, 0.8, 0.06)


# ---------------------------------------------------------------- windows
def lights(r, x0, y0, x1, y1, cols=2, rows=2, frame="#27443a", bar=0.045, blinds=(), seed=0.0, glow=0.0, meet=None, lead=0.0, night=True):
    """A window's glass and bars, and nothing round it: `cols` big lights, each cut in `rows`. meet: a thicker bar at that
    share of the height (the sashes' meeting rail). night: it may light at night (False for a door that stands open)."""
    lit, dark = mix(frame, "#ffffff", 0.35), mix(frame, "#000000", 0.5)
    r.fill(dark, r.box(x0, y0, x1, y1))
    r.fill(frame, r.box(x0 + 0.02, y0 + 0.01, x1 - 0.02, y1 - 0.02))
    e = 0.07
    w = (x1 - x0 - 2 * e - bar * (cols - 1)) / cols
    for i in range(cols):
        a = x0 + e + i * (w + bar)
        op.pane(r, a, y0 + e, a + w, y1 - e, blinds[i % len(blinds)] if blinds else 0.0, seed_x=seed + i * 1.3, warm=glow, lights=night)
        r.fill(lit, r.box(a - 0.02, y0 + e, a, y1 - e), 0.5)
    for j in range(1, rows):
        y = y0 + e + (y1 - y0 - 2 * e) * j / rows
        r.fill(frame, r.box(x0 + e, y - bar / 2, x1 - e, y + bar / 2))
        r.fill(lit, r.box(x0 + e, y + bar / 4, x1 - e, y + bar / 2), 0.6)
    if meet:
        y = y0 + (y1 - y0) * meet
        r.fill(frame, r.box(x0, y - 0.05, x1, y + 0.05))
        r.fill(lit, r.box(x0, y + 0.02, x1, y + 0.05), 0.6)
        r.shade(r.box(x0 + e, y - 0.13, x1 - e, y - 0.05), op.NIGHT, 0.5)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.02, 0.36)), op.NIGHT, 0.66)                 # the wall over it is thick
    r.shade(m * (1 - ramp(np.minimum(r.X - x0, x1 - r.X), 0.0, 0.11)), op.NIGHT, 0.45)


def daylight(r, x0, y0, x1, y1, cols=2, rows=2, frame="#e8e0cc", bar=0.05, land="#7d8a5a", seed=0.0, blinds=(), meet=None):
    """The same window from inside: sky, far trees, a glare along the bars."""
    t = np.clip((r.Y - y0) / (y1 - y0), 0, 1)
    m = r.box(x0, y0, x1, y1)
    r.fill("#d9e4e2", m)
    r.fill("#a9c3cf", m * ramp(t, 0.45, 1.0), 0.8)
    top = y0 + (y1 - y0) * (0.36 + 0.07 * np.sin((r.X + seed) * 2.3) + 0.04 * np.sin((r.X + seed) * 7.1))
    r.fill(land, m * (r.Y < top), 0.85)
    r.shade(m * (r.Y < top) * r.noise(0.25, 0.2), "#4a5a3a", 0.5)
    r.fill("#c8c2ac", m * (r.Y < y0 + (y1 - y0) * 0.12), 0.7)
    lit, dark = mix(frame, "#ffffff", 0.4), mix(frame, "#3a3024", 0.5)
    e = 0.07
    for i, bl_ in enumerate(blinds):
        w = (x1 - x0) / len(blinds)
        if bl_:
            q = r.box(x0 + i * w, y1 - (y1 - y0) * bl_, x0 + (i + 1) * w, y1)
            r.fill("#e2cd96", q)
            r.shade(q * (0.5 + 0.5 * np.sin(r.X * 30)), op.STAIN, 0.12)
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i / cols
        k = e if i in (0, cols) else bar / 2
        r.fill(dark, r.box(x - k, y0, x + k, y1))
        r.fill(frame, r.box(x - k * 0.6, y0, x + k * 0.6, y1))
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        k = e if j in (0, rows) else bar / 2
        r.fill(dark, r.box(x0, y - k, x1, y + k))
        r.fill(frame, r.box(x0, y - k * 0.6, x1, y + k * 0.6))
        r.fill(lit, r.box(x0, y + k * 0.2, x1, y + k * 0.6), 0.6)
    if meet:
        y = y0 + (y1 - y0) * meet
        r.fill(frame, r.box(x0, y - 0.05, x1, y + 0.05))


class Picture:
    """A piece of the sheet that stands in a gap w x h, with a margin round it (left, bottom, right, top)."""

    def __init__(self, region, w, h, margin=(0, 0, 0, 0), arch=0.0):
        self.region, self.w, self.h, self.margin, self.arch = region, w, h, margin, arch


class Sheet(op.Sheet):
    """oc_painter's sheet, packed into the tightest free corner instead of along a skyline, and no taller than it need be
    (a multiple of 64, at most the height asked for): a school has forty small pieces and ten long strips."""

    home = None                                                               # art/data/<name>_sheet.png, once a Civic owns it

    def pack(self):
        """As oc_painter's: a piece that was on the last build's sheet stays where it was, for a painting made by hand."""
        if self.packed:
            return
        g, was, cap = op.GUTTER, None, self.h
        if self.home and os.path.exists(op.layout_of(self.home)):
            import json
            with open(op.layout_of(self.home), encoding="utf-8") as f:
                was = json.load(f)
            self.path, self.h = self.home, min(cap, was["size"][1])
            stays = was["size"][1] <= cap and self._stay(was)
            self.path = None
            if stays:
                self.packed = True
                return
            self.h = cap
        cells = [(-(-(r.w + (0 if r.wrap else 2 * g)) // 8), -(-(r.h + 2 * g) // 8), 0 if r.wrap else g, r) for r in self.pieces]
        wide, need = self.w // 8, sum(c[0] * c[1] for c in cells) / (self.w // 8)
        for tall in range(max(8, int(need) // 8 * 8), self.h // 8 + 1, 8):
            for key in (lambda c: (-c[1], -c[0]), lambda c: -c[0] * c[1], lambda c: (-max(c[:2]), -min(c[:2])), lambda c: -c[0] - c[1]):
                spots = self._fit([c for c in cells if c[3].wrap] + sorted((c for c in cells if not c[3].wrap), key=key), wide, tall)
                if spots:
                    self.h, self.packed = tall * 8, True
                    for (x, y), (_, _, side, r) in spots:
                        r.rect = (x * 8 + side, y * 8 + g, r.w, r.h)
                    if was:
                        before = {q["name"]: q["rect"] for q in was["pieces"]}
                        op.shout(self.home, "THE LAYOUT MOVED: the pieces would not fit where they were, so the sheet was laid out afresh",
                                 [r.name for r in self.pieces if before.get(r.name) != list(r.rect)])
                    return
        raise ValueError("Sheet: %d x %d is too small; the pieces and gutters alone fill %d rows" % (self.w, self.h, need * 8))

    @staticmethod
    def _fit(cells, wide, tall):
        free, spots = [(0, 0, wide, tall)], []
        for c in cells:
            W, H = c[:2]
            fits = [(min(f[2] - W, f[3] - H), max(f[2] - W, f[3] - H), f) for f in free if f[2] >= W and f[3] >= H]
            if not fits:
                return None
            x, y = min(fits)[2][:2]
            left = []
            for a, b, p, q in free:
                if x >= a + p or x + W <= a or y >= b + q or y + H <= b:
                    left.append((a, b, p, q))
                    continue
                left += [n for n in ((a, b, x - a, q), (x + W, b, a + p - x - W, q), (a, b, p, y - b), (a, y + H, p, b + q - y - H)) if n[2] > 0 and n[3] > 0]
            free = [n for i, n in enumerate(left) if not any(j != i and o[0] <= n[0] and o[1] <= n[1] and o[0] + o[2] >= n[0] + n[2] and
                    o[1] + o[3] >= n[1] + n[3] and (o != n or j < i) for j, o in enumerate(left))]
            spots.append(((x, y), c))
        return spots


def gabled(x0, x1, z0, z1, eave, top, along="z", at=None, slack=0.12):
    """A room open to its roof, for Civic's `rooms`: its ridge runs along x or z, `at` its place across."""
    lo, hi = (x0, x1) if along == "z" else (z0, z1)
    at = (lo + hi) / 2 if at is None else at

    def within(x, y, z):
        q = x if along == "z" else z
        f = (q - lo) / (at - lo) if q < at else (hi - q) / (hi - at)
        return x0 <= x <= x1 and z0 <= z <= z1 and 0 <= y <= eave + (top - eave) * f - slack
    return within


def prism(points, y0, y1):
    """A room of any convex outline [(x, z), ...], for Civic's `rooms`: a bay, a wing at an angle."""
    cx, cz = sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)

    def within(x, y, z):
        if not y0 <= y <= y1:
            return False
        for (ax, az), (bx, bz) in zip(points, points[1:] + points[:1]):
            side = lambda px, pz: (bx - ax) * (pz - az) - (bz - az) * (px - ax)
            if side(x, z) * side(cx, cz) < 0:
                return False
        return True
    return within


# ---------------------------------------------------------------- the building
class Paint:
    def __init__(self, region, how, role, tint, grain, anchor, box=None, slide=0.37, over=None):
        self.region, self.how, self.role, self.tint, self.grain, self.anchor, self.box = region, how, role, tint, grain, anchor, box
        self.slide, self.over = slide, over


class Mats(dict):
    """m["brick"]: a stand-in material that carries only its role's name until the paint goes on."""

    def __missing__(self, role):
        import oc_build as oc
        self[role] = oc.mat(role, "#808080")
        return self[role]


class Poly:
    __slots__ = ("pts", "uv", "tint", "role", "inside", "shade")

    def __init__(self, pts, uv, tint, role):
        self.pts, self.uv, self.tint, self.role, self.inside, self.shade = pts, uv, tint, role, False, None


def _normal(p):
    p = np.asarray(p, float)
    n = np.zeros(3)
    for i in range(1, len(p) - 1):
        n += np.cross(p[i] - p[0], p[i + 1] - p[0])
    return n / (np.linalg.norm(n) or 1)


class Civic(Build):
    def __init__(self, name, sheet, rooms=(), px=45):
        super().__init__(name)
        self.m = Mats()
        self.first = self.m["solid"]
        self.sheet, self.rooms, self.px = sheet, list(rooms), px
        self.paints, self.polys, self.mass, self._plain = {}, [], [], {}
        self.rng = np.random.default_rng(11)
        sheet.home = os.path.join(ROOT, "art", "data", name + "_sheet.png")

    # --- the sheet
    def piece(self, mw, mh, px=None, wrap=False, name=""):
        """Room on the sheet for mw x mh metres. name: what it is, in plain words, for whoever paints it by hand; a role's
        paint takes the role's name, and `name_all` names a script's dict of pieces by its keys."""
        px = px or self.px
        if wrap:                                                          # a strip right across: all of these first
            r = self.sheet.place(self.sheet.w, int(round(mh * px)), self.sheet.w / px, mh, wrap=True, name=name or "strip")
        else:
            r = self.sheet.place(max(4, int(round(mw * px))), max(4, int(round(mh * px))), mw, mh, name=name or "piece")
        r.unnamed = not name
        return r

    def call(self, region, name):
        """A name for a piece that has none yet."""
        if getattr(region, "unnamed", False):
            taken = {p.name for p in self.sheet.pieces if p is not region}
            name = name.replace("_", " ")
            region.name = next(n for n in [name] + ["%s %d" % (name, i) for i in range(2, 999)] if n not in taken)
            region.unnamed = False

    def name_all(self, pieces, words=None, tail=""):
        """pieces: {key: Region or Picture, or a list of them}. words: {key: a plainer name}."""
        for k, v in pieces.items():
            for q in v if isinstance(v, (list, tuple)) else [v]:
                q = q.region if isinstance(q, Picture) else q
                if isinstance(q, op.Region):
                    self.call(q, (words or {}).get(k, str(k)) + tail)

    def plain(self, colour, side=16, wear=0.08, draw=None):
        """A small square of one worn colour (metres: one by one)."""
        key = (colour, side, wear)
        if draw is None and key in self._plain:
            return self._plain[key]
        r = self.sheet.place(side, side, 1.0, 1.0, name="plain")
        r.unnamed = True
        r.fill(colour)
        r.mottle(0.45, 0.45, wear)
        r.shade(1 - ramp(r.Y, 0.0, 0.25), op.SOOT, 0.22)
        r.light(r.box(0, 0.93, 1, 1), "#ffffff", 0.18)
        if draw:
            draw(r)
        else:
            self._plain[key] = r
        return r

    def paint(self, name, region, how="fit", role="painted", tint=1.0, grain=False, anchor="foot", box=None, slide=0.37, over=None):
        """How a role's faces are painted. how: "strip" goes round for ever sideways and is cut every region.mh upwards;
        "fit" is stretched over each face; "true" keeps its size if the face is smaller than the piece. grain: the piece's
        length runs along the face's longer side. anchor: "foot", rows start at each face's own foot; "zero", at height 0. slide: how far along
        each row starts from the last, of the strip's length (0: seams run on). over: the paint for the rows over the first."""
        self.paints[name] = Paint(region, how, role, tint, grain, anchor, box, slide, "plaster" if name == "lined" and over is None else over)
        self.call(region, {"lined": "inside wall"}.get(name, name) + (" colour" if region.mw == 1.0 == region.mh else ""))
        return self.m[name]

    def plains(self, colours, side=16):
        for n, c in colours.items():
            self.paint(n, self.plain(c, side), "fit")

    # --- faces
    def _add(self, pts, uv, tint=1.0, role="painted"):
        self.polys.append(Poly([tuple(float(c) for c in p) for p in pts], [tuple(q) for q in uv], tint, role))

    def picture(self, pts, uv, tint=1.0, role="painted", flip=False):
        """Four corners (bottom left, bottom right, top right, top left as seen) showing a piece: a Region, a Picture or
        what Region.uv gave."""
        uv = uv.region.uv() if isinstance(uv, Picture) else uv.uv() if isinstance(uv, op.Region) else uv
        u0, v0, u1, v1 = op.flip(uv) if flip else uv
        self._add(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint, role)

    def corners(self, way, a0, a1, y0, y1, at):
        """A flat rectangle that looks `way` ("s", "n", "e", "w", "u", "d"), a along x (or z), y up (or z for u and d)."""
        return {"s": [(a0, y0, at), (a1, y0, at), (a1, y1, at), (a0, y1, at)], "n": [(a1, y0, at), (a0, y0, at), (a0, y1, at), (a1, y1, at)],
                "e": [(at, y0, a1), (at, y0, a0), (at, y1, a0), (at, y1, a1)], "w": [(at, y0, a0), (at, y0, a1), (at, y1, a1), (at, y1, a0)],
                "u": [(a0, at, y1), (a1, at, y1), (a1, at, y0), (a0, at, y0)], "d": [(a0, at, y0), (a1, at, y0), (a1, at, y1), (a0, at, y1)]}[way]

    def show(self, way, a0, a1, y0, y1, at, uv, **k):
        """A picture on a flat rectangle."""
        self.picture(self.corners(way, a0, a1, y0, y1, at), uv, **k)

    def rect(self, way, a0, a1, y0, y1, at, name, **k):
        """A role's paint on a flat rectangle."""
        self.poly(self.corners(way, a0, a1, y0, y1, at), name, **k)

    def poly(self, pts, name, look=None, base=None, tint=None, turn=False):
        """A role's paint on any flat, convex outline. look: turn it to face this way if it does not. base: the height its
        rows are counted from. turn: the strip runs up the face."""
        p = self.paints[name]
        r = p.region
        P = [np.array(q, float) for q in pts]
        n = _normal(P)
        if look is not None and np.dot(n, look) < 0:
            P, n = P[::-1], -n
        if abs(n[1]) > 0.97:
            U, V = np.array([1.0, 0, 0]), np.array([0, 0, -1.0 if n[1] > 0 else 1.0])
        else:
            U = np.cross((0, 1, 0), n)
            U /= np.linalg.norm(U)
            V = np.cross(n, U)
        uv = np.array([(q @ U, q @ V) for q in P])
        du, dv = np.ptp(uv[:, 0]), np.ptp(uv[:, 1])
        if turn or (p.grain and dv > du * 1.02):
            uv = np.stack([uv[:, 1], -uv[:, 0]], axis=1)
            du, dv = dv, du
        tint = p.tint if tint is None else tint
        self.sheet.pack()
        x, y, w, h = r.rect

        def px(u, v):
            a = x + u / r.mw * w
            if not r.wrap:
                a = min(max(a, x + 0.5), x + w - 0.5)
            return (a, min(max(y + h - v / r.mh * h, y + 0.5), y + h - 0.5))
        lo = uv.min(axis=0)
        if p.how != "strip":
            if p.box:
                (a0, b0, a1, b1) = p.box
            else:
                a0, b0, a1, b1 = 0, 0, r.mw, r.mh
            su, sv = (a1 - a0) / max(du, 1e-6), (b1 - b0) / max(dv, 1e-6)
            if p.how == "true":
                su, sv = min(1.0, su), min(1.0, sv)
                a0 += self.rng.random() * max(0.0, (a1 - a0) - du * su)
                b0 += self.rng.random() * max(0.0, (b1 - b0) - dv * sv)
            self._add(P, [px(a0 + (u - lo[0]) * su, b0 + (v - lo[1]) * sv) for u, v in uv], tint, p.role)
            return
        v0 = lo[1] if base is None and p.anchor == "foot" else (base or 0.0)
        rel = uv[:, 1] - v0
        top = rel.max()
        if r.mh < top <= r.mh * 1.34 and rel.min() > -1e-4:
            rel = rel * (r.mh / top)                                         # squashed a little sooner than cut
            top = r.mh
        first, last = int(math.floor(rel.min() / r.mh + 1e-4)), int(math.ceil(top / r.mh - 1e-4))
        slide = p.slide * r.mw
        for k in range(first, max(last, first + 1)):
            a, b = k * r.mh, (k + 1) * r.mh
            piece = [(P[i], uv[i, 0], rel[i]) for i in range(len(P))]
            for limit, sign in ((a, 1), (b, -1)):
                out = []
                for i in range(len(piece)):
                    (q0, u0, t0), (q1, u1, t1) = piece[i], piece[(i + 1) % len(piece)]
                    d0, d1 = (t0 - limit) * sign, (t1 - limit) * sign
                    if d0 >= -1e-7:
                        out.append((q0, u0, t0))
                    if (d0 > 1e-7 and d1 < -1e-7) or (d0 < -1e-7 and d1 > 1e-7):
                        f = d0 / (d0 - d1)
                        out.append((q0 + (q1 - q0) * f, u0 + (u1 - u0) * f, limit))
                piece = out
                if len(piece) < 3:
                    break
            if len(piece) >= 3 and np.linalg.norm(sum(np.cross(piece[i][0] - piece[0][0], piece[i + 1][0] - piece[0][0]) for i in range(1, len(piece) - 1))) > 1e-5:
                if p.over and k >= 1:
                    self.poly([q for q, _, _ in piece], p.over)
                    continue
                off = math.floor(piece[0][1] / r.mw) * r.mw - slide * (k - first)
                self._add([q for q, _, _ in piece], [px(u - off, t - a) for _, u, t in piece], tint, p.role)

    # --- walls
    def wall(self, along, at, a, c, y0, y1, out=1, face="brick", line=None, gaps=(), t=0.3, solid=True, reveal="reveal", top=None, base=None,
             line_base=None, skip_out=(), cap=None):
        """One storey of a wall standing at `at`: its outdoor face (`face`), its indoor face (`line`) and the solid.
        gaps: (middle, width, sill, head[, picture outside[, picture inside]]); with no picture it is a way through.
        skip_out: spans (a, c) of the outdoor face not drawn, hidden by something. cap: a paint for its top."""
        from oxgate_shapes import pieces_of
        ways = ("s", "n") if along == "x" else ("e", "w")
        front, back = ways if out > 0 else ways[::-1]
        for side, name, k in ((front, face, 4), (back, line, 5)):
            if not name:
                continue
            place = at + (out if k == 4 else -out) * t / 2
            holes, pics = [], []
            for g in gaps:
                pic = g[k] if len(g) > k else None
                u, w, s, h = g[:4]
                if pic is None:
                    if (len(g) <= 4 or g[4] is None) and h > y0 + 1e-6 and s < y1 - 1e-6:
                        holes.append((u, w, max(s, y0), min(h, y1)))
                    continue
                kx, ky = w / pic.w, (h - s) / pic.h
                l, d, r_, q = (pic.margin[0] * kx, pic.margin[1] * ky, pic.margin[2] * kx, pic.margin[3] * ky)
                if side in ("n", "e"):
                    l, r_ = r_, l
                x0, x1, b0, b1 = u - w / 2 - l, u + w / 2 + r_, s - d, h + q
                if b1 <= y0 + 1e-6 or b0 >= y1 - 1e-6:
                    continue
                holes.append(((x0 + x1) / 2, x1 - x0, max(b0, y0), min(b1, y1)))
                if y0 <= (b0 + b1) / 2 < y1:                                  # it belongs to the storey its middle is in
                    pics.append((x0, x1, b0, b1, pic, g[6] if len(g) > 6 else False))
            spans = [(a, c)]
            if k == 4:
                for s0, s1 in skip_out:
                    spans = [q for p0, p1 in spans for q in ((p0, min(p1, s0)), (max(p0, s1), p1)) if q[1] - q[0] > 1e-3]
            for p0, p1 in spans:
                for q0, q1, b0, b1 in pieces_of(p0, p1, y0, y1, holes):
                    self.rect(side, q0, q1, b0, b1, place, name, base=(y0 if base is None else base) if k == 4 else (y0 if line_base is None else line_base))
            for x0, x1, b0, b1, pic, turned in pics:
                self.show(side, x0, x1, b0, b1, place, pic, flip=turned)
                if pic.arch and k == 4:
                    self._arch(along, place + out * 0.015, side, x0, x1, b1, pic.arch * (x1 - x0) / pic.region.mw, name, base=y0 if base is None else base)
        for g in gaps:                                                    # a way through: its two cheeks and its head
            if reveal and (len(g) <= 4 or g[4] is None) and g[3] > y0 and g[2] < y1:
                u, w, s, h = g[0], g[1], max(g[2], y0), min(g[3], y1)
                lo, hi = at - t / 2, at + t / 2
                sides = ("e", "w") if along == "x" else ("s", "n")
                self.rect(sides[0], lo, hi, s, h, u - w / 2, reveal)
                self.rect(sides[1], lo, hi, s, h, u + w / 2, reveal)
                if g[3] < y1 - 1e-6:
                    self.rect("d", *((u - w / 2, u + w / 2, lo, hi) if along == "x" else (lo, hi, u - w / 2, u + w / 2)), h, reveal)
                if s > y0 + 0.05:
                    self.rect("u", *((u - w / 2, u + w / 2, lo, hi) if along == "x" else (lo, hi, u - w / 2, u + w / 2)), s, reveal)
        if cap:
            self.rect("u", *((a, c, at - t / 2, at + t / 2) if along == "x" else (at - t / 2, at + t / 2, a, c)), y1, cap)
        open_ = [g[:4] for g in gaps if len(g) <= 4 or g[4] is None]
        for p0, p1, b0, b1 in pieces_of(a, c, y0, y1, [(u, w, max(s, y0), min(h, y1)) for u, w, s, h in open_ if h > y0 and s < y1]):
            c_, s_ = (((p0 + p1) / 2, (b0 + b1) / 2, at), (p1 - p0, b1 - b0, t)) if along == "x" else ((at, (b0 + b1) / 2, (p0 + p1) / 2), (t, b1 - b0, p1 - p0))
            self.mass.append((c_[0] - s_[0] / 2, c_[0] + s_[0] / 2, b0, b1, c_[2] - s_[2] / 2, c_[2] + s_[2] / 2))
            if solid:
                self.hit(c_, s_)

    def _arch(self, along, place, side, x0, x1, top, ring, name, base, steps=3):
        """The two corners of wall over a round head, laid just proud of the window's picture. ring: how far the picture's
        own stones reach outside the opening's curve (0: the curve touches the picture's sides)."""
        r = (x1 - x0) / 2 - ring
        cx = (x0 + x1) / 2
        rr = r + ring
        cy = top - rr
        for s in (-1, 1):
            arc = [(cx + s * rr * math.sin(math.pi / 2 * i / steps), cy + rr * math.cos(math.pi / 2 * i / steps)) for i in range(steps + 1)]
            corner = (cx + s * rr, top)
            look = WAYS[side]
            for p, q in zip(arc, arc[1:]):
                tri = [corner, p, q]
                if abs((p[0] - corner[0]) * (q[1] - corner[1]) - (p[1] - corner[1]) * (q[0] - corner[0])) < 1e-5:
                    continue
                self.poly([(u, y, place) if along == "x" else (place, y, u) for u, y in tri], name, look=look, base=base)

    def open_arch(self, along, at, gap, out, front, back, ring, wide=0.4, t=0.3, steps=4):
        """The round head of a way through: the wall's corners over it, its curved underside, and a ring of stones outside."""
        u, w, s, h = gap[:4]
        r = w / 2
        cy = h - r
        arc = [(math.cos(math.pi * i / (2 * steps)), math.sin(math.pi * i / (2 * steps))) for i in range(2 * steps + 1)]

        def at3(x, y, d):
            return (x, y, at + d) if along == "x" else (at + d, y, x)
        for d, name, look in ((out * t / 2, front, out), (-out * t / 2, back, -out)):
            v = (0, 0, look) if along == "x" else (look, 0, 0)
            for (c0, s0), (c1, s1) in zip(arc, arc[1:]):
                corner = (u + r * (1 if c0 + c1 > 0 else -1), h)
                tri = [corner, (u + r * c0, cy + r * s0), (u + r * c1, cy + r * s1)]
                if abs((tri[1][0] - corner[0]) * (tri[2][1] - corner[1]) - (tri[1][1] - corner[1]) * (tri[2][0] - corner[0])) > 1e-5:
                    self.poly([at3(x, y, d) for x, y in tri], name, look=v)
        v = (0, 0, out) if along == "x" else (out, 0, 0)
        for (c0, s0), (c1, s1) in zip(arc, arc[1:]):
            m = ((c0 + c1) / 2, (s0 + s1) / 2)
            look = (-m[0], -m[1], 0) if along == "x" else (0, -m[1], -m[0])
            self.poly([at3(u + r * c0, cy + r * s0, -t / 2), at3(u + r * c1, cy + r * s1, -t / 2), at3(u + r * c1, cy + r * s1, t / 2), at3(u + r * c0, cy + r * s0, t / 2)], ring, look=look)
            if wide:
                q = r + wide
                self.poly([at3(u + r * c0, cy + r * s0, out * (t / 2 + 0.03)), at3(u + r * c1, cy + r * s1, out * (t / 2 + 0.03)),
                           at3(u + q * c1, cy + q * s1, out * (t / 2 + 0.03)), at3(u + q * c0, cy + q * s0, out * (t / 2 + 0.03))], ring, look=v)

    def disc(self, way, c, r, name, sides=10, uv=None):
        """A round flat picture (a clock, a wheel) of `sides` corners that looks `way`."""
        x, y, z = c
        pts, spots = [], []
        for i in range(sides):
            a = math.tau * (i + 0.5) / sides
            p, q = math.cos(a), math.sin(a)
            pts.append({"s": (x + r * p, y + r * q, z), "n": (x - r * p, y + r * q, z), "e": (x, y + r * q, z - r * p), "w": (x, y + r * q, z + r * p),
                        "u": (x + r * p, y, z - r * q)}[way])
            spots.append((0.5 + 0.5 * p, 0.5 + 0.5 * q))
        u0, v0, u1, v1 = (uv or self.paints[name].region).uv()
        self._add(pts, [(u0 + (u1 - u0) * p, v0 + (v1 - v0) * q) for p, q in spots])

    def gable(self, *a, **k):
        if a and isinstance(a[0], str):
            return self.gable_end(*a, **k)
        return super().gable(*a, **k)

    def gable_end(self, along, at, outline, out=1, face="brick", line=None, t=0.3, solid=True, base=None, line_base=None):
        """A convex piece of wall of any outline [(u, y), ...]: the gable over a storey."""
        def ring(d):
            return [(u, y, at + d) if along == "x" else (at + d, y, u) for u, y in outline]
        look = np.array((0, 0, out) if along == "x" else (out, 0, 0))
        low = min(y for _, y in outline)
        self.poly(ring(out * t / 2), face, look=look, base=low if base is None else base)
        if line:
            self.poly(ring(-out * t / 2), line, look=-look, base=low if line_base is None else line_base)
        if solid:
            self.loft(ring(-t / 2), ring(t / 2), solid=True, seen=False)

    def loft(self, ra, rb, name="solid", solid=False, seen=True):
        from oxgate_shapes import loft
        loft(self, ra, rb, self.m[name], solid=solid, seen=seen)

    def bar(self, p, q, w, h, name, solid=False):
        """A straight bar from p to q, w across and h deep: an arm, a leaning back rest, a brace."""
        p, q = np.array(p, float), np.array(q, float)
        d = (q - p) / np.linalg.norm(q - p)
        s = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.95 else (0, 0, 1))
        s = s / np.linalg.norm(s) * w / 2
        u = np.cross(s, d)
        u = u / np.linalg.norm(u) * h / 2
        ring = lambda c: [tuple(c - s - u), tuple(c + s - u), tuple(c + s + u), tuple(c - s + u)]
        self.loft(ring(p), ring(q), name, solid=solid)

    def turned(self, x, z, rings, names, n=7, solid=0.0, top=True):
        """Something round standing at (x, z): rings [(y, radius), ...] from the ground up, a paint for each band between
        them (one name does for all). A last radius of 0 is a point. solid: how much of its widest a body bumps into."""
        names = [names] * len(rings) if isinstance(names, str) else list(names)
        at = lambda y, r, i: (x + r * math.cos(math.tau * i / n), y, z + r * math.sin(math.tau * i / n))
        for (y0, r0), (y1, r1), name in zip(rings, rings[1:], names):
            for i in range(n):
                a = math.tau * (i + 0.5) / n
                q = [at(y0, r0, i), at(y0, r0, i + 1)] + ([at(y1, r1, i + 1), at(y1, r1, i)] if r1 > 1e-6 else [(x, y1, z)])
                if r0 < 1e-6:
                    q = q[1:]
                self.poly(q, name, look=(math.cos(a), (r0 - r1) / max(y1 - y0, 1e-6), math.sin(a)))
        y, r = rings[-1]
        if top and r > 1e-6:
            self.poly([at(y, r, i) for i in range(n)], names[min(len(rings) - 1, len(names) - 1)], look=(0, 1, 0))
        if solid:
            w, y0 = 2 * solid * max(r for _, r in rings), rings[0][0]
            self.hit((x, (y0 + y) / 2, z), (w, y - y0, w))

    def slope(self, pts, name, under=None, edge=None, thick=0.16, solid=True, edges=None, base=None, tint=None):
        """A roof plane: its corners, level or sloped, in order; `edges` names the sides (0 is corner 0 to 1) that show."""
        P = [tuple(p) for p in pts]
        n = _normal(P)
        if n[1] < 0:
            P = P[::-1]
            if edges is not None:
                k = len(P)
                edges = [(k - 2 - e) % k for e in edges]
        self.poly(P, name, base=base, tint=tint)
        L = [(x, y - thick, z) for x, y, z in P]
        if under:
            self.poly(L[::-1], under)
        if edge:
            mid = np.mean(np.array(P), axis=0)
            for i in range(len(P)) if edges is None else edges:
                j = (i + 1) % len(P)
                q = [L[i], L[j], P[j], P[i]]
                self.poly(q, edge, look=(np.array(P[i]) + np.array(P[j])) / 2 - mid)
        if solid:
            self.loft(L, P, solid=True, seen=False)

    def floor(self, x0, x1, z0, z1, y, name, holes=(), thick=0.25, under=None, solid=True, edge=None):
        """A floor with its top at y, less its holes (x0, x1, z0, z1)."""
        zs = sorted({z0, z1} | {min(max(z, z0), z1) for h in holes for z in h[2:]})
        for a, c in zip(zs, zs[1:]):
            x = x0
            for h in sorted(h for h in holes if h[2] <= a + 1e-6 and h[3] >= c - 1e-6) + [(x1, x1, a, c)]:
                if h[0] - x > 0.01 and c - a > 0.01:
                    if name:
                        self.rect("u", x, h[0], a, c, y, name)
                    if under:
                        self.rect("d", x, h[0], a, c, y - thick, under)
                    self.mass.append((x, h[0], y - thick, y, a, c))
                    if solid:
                        self.hit(((x + h[0]) / 2, y - thick / 2, (a + c) / 2), (h[0] - x, thick, c - a))
                x = max(x, h[1])
        if edge:
            for hx0, hx1, hz0, hz1 in holes:
                for side, q0, q1, pl in (("e", hz0, hz1, hx0), ("w", hz0, hz1, hx1), ("s", hx0, hx1, hz0), ("n", hx0, hx1, hz1)):
                    self.rect(side, q0, q1, y - thick, y, pl, edge)

    def pad(self, x0, x1, z0, z1, name, top=0.04, edge=None, sides="nsew", solid=True):
        """A patch of ground: a path, a yard, a room's floor on the earth. Solid. edge: its kerb's paint."""
        self.rect("u", x0, x1, z0, z1, top, name)
        if edge:
            for w in sides:
                a0, a1, at = {"n": (x0, x1, z0), "s": (x0, x1, z1), "e": (z0, z1, x1), "w": (z0, z1, x0)}[w]
                self.rect(w, a0, a1, 0.0 if top < 0.1 else -0.3, top, at, edge)
        if solid:
            self.hit(((x0 + x1) / 2, top - 0.04, (z0 + z1) / 2), (x1 - x0, 0.08, z1 - z0))

    def skirt(self, x0, x1, z0, z1, name, up=0.0, down=1.6, sides="nsew", out=0.06):
        """The foot of a building carried on down below zero, for a slope; and up, as a plinth `out` proud."""
        x0, x1, z0, z1 = x0 - out, x1 + out, z0 - out, z1 + out
        for w in sides:
            a0, a1, at = {"n": (x0, x1, z0), "s": (x0, x1, z1), "e": (z0, z1, x1), "w": (z0, z1, x0)}[w]
            self.rect(w, a0, a1, -down, up, at, name, base=up - self.paints[name].region.mh * math.ceil((down + up) / self.paints[name].region.mh - 1e-6))

    # --- made things
    def block(self, c, s, name, pics=None, solid=False, sides="nsewu", tint=1.0):
        """A box of only the named sides, some of them pictures: pics = {"s": Region}."""
        x0, x1, y0, y1, z0, z1 = c[0] - s[0] / 2, c[0] + s[0] / 2, c[1] - s[1] / 2, c[1] + s[1] / 2, c[2] - s[2] / 2, c[2] + s[2] / 2
        for w in sides:
            a = {"s": (x0, x1, y0, y1, z1), "n": (x0, x1, y0, y1, z0), "e": (z0, z1, y0, y1, x1), "w": (z0, z1, y0, y1, x0), "u": (x0, x1, z0, z1, y1), "d": (x0, x1, z0, z1, y0)}[w]
            if pics and w in pics:
                self.show(w, *a, pics[w], tint=tint)
            else:
                self.rect(w, *a, name, tint=tint)
        if solid:
            self.hit(c, s)

    def leaf(self, along, at, gap, out, pic, edge, leaves=1, inwards=True, hinge=1, t=0.3, swing=90.0, inside_pic=None):
        """A way through's door leaves, standing open: thin, both faces painted."""
        u, w, s, h = gap[:4]
        lw = w / leaves
        for i in range(leaves):
            k = (-1 if i == 0 else 1) if leaves == 2 else hinge
            d = -1 if inwards else 1
            hu, hd = u + k * (w / 2 - 0.02), at + out * d * (t / 2 - 0.02)
            a = math.radians(swing)
            du, dd = -k * math.cos(a), out * d * math.sin(a)
            nu, nd = -dd * 0.025, du * 0.025
            p0, p1 = (hu, hd), (hu + du * (lw - 0.03), hd + dd * (lw - 0.03))

            def pt(q, y, s_):
                x, z = q[0] + nu * s_, q[1] + nd * s_
                return (x, y, z) if along == "x" else (z, y, x)
            for s_ in (1, -1):
                q = [pt(p0, s + 0.02, s_), pt(p1, s + 0.02, s_), pt(p1, h - 0.02, s_), pt(p0, h - 0.02, s_)]
                n = _normal(q)
                want = np.array((nu * s_, 0, nd * s_) if along == "x" else (nd * s_, 0, nu * s_))
                turned = np.dot(n, want) < 0
                if turned:
                    q = [q[1], q[0], q[3], q[2]]
                self.picture(q, (inside_pic or pic) if s_ < 0 else pic, flip=turned)
            q = [pt(p1, s + 0.02, 1), pt(p1, s + 0.02, -1), pt(p1, h - 0.02, -1), pt(p1, h - 0.02, 1)]
            self.poly(q, edge, look=(du, 0, dd) if along == "x" else (dd, 0, du))

    def casing(self, along, at, gap, out, name, wide=0.12, t=0.3, proud=0.02):
        """Flat boards round a way through."""
        u, w, s, h = gap[:4]
        side = {("x", 1): "s", ("x", -1): "n", ("z", 1): "e", ("z", -1): "w"}[(along, out)]
        pl = at + out * (t / 2 + proud)
        for a0, a1, b0, b1 in ((u - w / 2 - wide, u - w / 2, s, h + wide), (u + w / 2, u + w / 2 + wide, s, h + wide), (u - w / 2, u + w / 2, h, h + wide)):
            self.rect(side, a0, a1, b0, b1, pl, name)

    def stair(self, along, u0, u1, c0, c1, y0, y1, tread, side, under=None, filled=False, solid=True, sides=(1, -1), rise=0.175):
        """A flight from u0 (at y0) to u1 (at y1) along "x" or "z", c0 to c1 across: every step a real tread and riser, a
        closed string each side, one ramp for the solid."""
        n = max(1, round((y1 - y0) / rise))
        d = 1 if u1 > u0 else -1

        def P(u, y, c):
            return (u, y, c) if along == "x" else (c, y, u)
        face = np.array((-d, 0, 0) if along == "x" else (0, 0, -d))
        for i in range(n):
            ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            self.poly([P(ua, ya, c0), P(ua, ya, c1), P(ua, yb, c1), P(ua, yb, c0)], side, look=face)
            self.poly([P(ua, yb, c0), P(ua, yb, c1), P(ub, yb, c1), P(ub, yb, c0)], tread, look=(0, 1, 0))
        run = (u1 - u0) / n
        lift = (y1 - y0) / n
        for k in sides:
            c = c1 + 0.03 if k > 0 else c0 - 0.03
            look = (0, 0, k) if along == "x" else (k, 0, 0)
            top = [P(u0, y0 + lift + 0.05, c), P(u1 - run, y1 + 0.05, c), P(u1, y1 + 0.05, c)]
            low = [P(u1, y0, c), P(u0, y0, c)] if filled else [P(u1, y1 - 0.42, c), P(u0 + run * 1.2, y0, c), P(u0, y0, c)]
            self.poly(top + low, side, look=look)
            self.poly([P(u0, y0 + lift + 0.05, c), P(u1 - run, y1 + 0.05, c), P(u1 - run, y1 + 0.05, c - k * 0.06), P(u0, y0 + lift + 0.05, c - k * 0.06)], side, look=(0, 1, 0))
        if under and not filled:
            self.poly([P(u0 + run * 1.2, y0, c0), P(u0 + run * 1.2, y0, c1), P(u1, y1 - 0.42, c1), P(u1, y1 - 0.42, c0)], under, look=(0, -1, 0))
        if solid:
            ring = [(u0, y0 - 0.1), (u1, y0 - 0.1 if filled else y1 - 0.42), (u1, y1), (u0, y0)]
            self.loft([P(u, y, c0) for u, y in ring], [P(u, y, c1) for u, y in ring], solid=True, seen=False)

    def rail(self, p, q, name, h=1.0, every=1.6, solid=True, bars=1, post=None, thick=0.05):
        """A rail over two floor points, level or up a stair: a top rail, a bar, square posts of four faces."""
        from oxgate_shapes import loft
        post = post or name
        lines = [(h, 0.07)] + [(h * (i + 1) / (bars + 1), 0.04) for i in range(bars)]
        for y, w in lines:
            self.beam((p[0], p[1] + y, p[2]), (q[0], q[1] + y, q[2]), w, w, self.m[name])
        n = max(1, round(math.dist(p, q) / every))
        for i in range(n + 1):
            x, y, z = (p[j] + (q[j] - p[j]) * i / n for j in range(3))
            self.block((x, y + h / 2, z), (thick, h, thick), post, sides="nsew")
        if solid:
            lo = [(p[0], p[1], p[2]), (q[0], q[1], q[2]), (q[0], q[1] + h, q[2]), (p[0], p[1] + h, p[2])]
            dx, dz = q[0] - p[0], q[2] - p[2]
            k = 0.05 / (math.hypot(dx, dz) or 1.0)
            loft(self, [(x - dz * k, y, z + dx * k) for x, y, z in lo], [(x + dz * k, y, z - dx * k) for x, y, z in lo], self.first, solid=True, seen=False)

    def table_at(self, x, y, z, sx, sz, h=0.75, solid=True):
        """A table: one box, its sides painted with legs and the dark between them. self.tables = (long side, end, top)."""
        long_, end, top = self.tables
        wide = sx >= sz
        pics = {"n": long_ if wide else end, "s": long_ if wide else end, "e": end if wide else long_, "w": end if wide else long_, "u": top}
        self.block((x, y + h / 2, z), (sx, h, sz), "wood", pics=pics)
        if solid:
            self.hit((x, y + h / 2, z), (sx, h, sz))

    def post(self, x, z, y0, y1, w, name, solid=True):
        self.block((x, (y0 + y1) / 2, z), (w, y1 - y0, w), name, sides="nsew")
        if solid:
            self.hit((x, (y0 + y1) / 2, z), (w, y1 - y0, w))

    # --- from shapes to painted faces
    def _collect(self):
        """What was built with box, beam, lathe and the rest: closed shapes. Faces buried in another shape or on the ground go."""
        import bmesh
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        bm = self.seen.bm
        if not bm.faces:
            return
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        many = [f for f in bm.faces if len(f.verts) > 8]
        if many:
            bmesh.ops.triangulate(bm, faces=many)
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm)
        names = [m.name for m in self.seen.slots]
        rays = [Vector(v).normalized() for v in ((0.31, 0.52, 0.79), (-0.62, 0.33, 0.71), (0.17, -0.81, 0.56), (-0.43, -0.37, 0.82), (0.7, 0.1, -0.7))]

        def buried(p):
            g = (p.x, p.z, -p.y)
            if any(a < g[0] < c and d < g[1] < e and f < g[2] < h for a, c, d, e, f, h in self.mass):
                return True
            inside = 0
            for r in rays:
                hit = tree.ray_cast(p, r, 60.0)
                if hit[0] is not None and hit[1].dot(r) > 0:
                    inside += 1
            return inside >= 4
        self.culled = 0
        for f in bm.faces:
            co = [v.co for v in f.verts]
            mid = sum(co, Vector((0, 0, 0))) / len(co)
            if f.normal.z < -0.9 and mid.z < 0.12:
                self.culled += 1
                continue
            spots = [mid] + [mid.lerp(c, 0.93) for c in co]
            if all(buried(s + f.normal * 0.006) for s in spots):
                self.culled += 1
                continue
            self.poly([(c.x, c.z, -c.y) for c in co], names[f.material_index])

    def _split(self):
        for p in self.polys:
            c = np.mean(np.array(p.pts), axis=0) + _normal(p.pts) * 0.06
            p.inside = any(r(*c) if callable(r) else r[0] <= c[0] <= r[1] and r[2] <= c[1] <= r[3] and r[4] <= c[2] <= r[5] for r in self.rooms)

    def bake(self, rays=56, reach=3.0, strength=0.62, ground=(0.72, 2.4), floor=0.34, indoor=0.98, indoor_reach=1.5, indoor_strength=0.5, tint_at=None):
        """Soft shade in every corner, and grime near the ground: oc_painter.Skin.bake's way, for faces of any outline."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        verts, tris = [], []
        for p in self.polys:
            i = len(verts)
            verts += p.pts
            tris += [(i, i + k, i + k + 1) for k in range(1, len(p.pts) - 1)]
        g = len(verts)
        verts += [(-300, -0.02, -300), (300, -0.02, -300), (300, -0.02, 300), (-300, -0.02, 300)]
        tris += [(g, g + 1, g + 2), (g, g + 2, g + 3)]
        tree = BVHTree.FromPolygons(verts, tris)
        rng = np.random.default_rng(3)
        ball = rng.normal(size=(rays, 3))
        ball /= np.linalg.norm(ball, axis=1)[:, None]
        seen = {}
        for p in self.polys:
            P = np.array(p.pts)
            n = _normal(P)
            mid = P.mean(axis=0)
            far_, k_ = (indoor_reach, indoor_strength) if p.inside else (reach, strength)
            out = []
            for q in P:
                key = (tuple(np.round(q, 2)), tuple(np.round(n, 2)), tuple(np.sign(np.round(mid - q, 2))), p.inside)
                if key not in seen:
                    to = mid - q
                    L = np.linalg.norm(to) or 1
                    at = q + to / L * min(0.35 + (0 if p.inside else 0.06 * L), L * 0.4) + n * 0.02
                    dirs = ball + n * 1.001
                    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
                    hit = 0.0
                    for d in dirs:
                        h = tree.ray_cast(Vector(at), Vector(d), far_)
                        if h[0] is not None and abs(np.dot(h[1], n)) > 0.95 and abs(np.dot(np.array(h[0]) - at, n)) < 0.06:
                            h = tree.ray_cast(h[0] + Vector(d) * 0.005, Vector(d), far_)      # a sign or a sill flat to the wall shades nothing
                        if h[0] is not None:
                            hit += 1 - (h[3] / far_) ** 1.5
                    a = 1 - k_ * hit / rays
                    if p.inside:
                        a *= indoor
                    else:
                        a *= ground[0] + (1 - ground[0]) * float(ramp(np.float32(q[1]), 0.0, ground[1])) if abs(n[1]) < 0.7 else 1.0
                    a = max(a, floor)
                    c = np.array([a ** 0.90, a, a ** 1.06])
                    if tint_at:
                        c = c * np.array(tint_at(q, n, p.inside))
                    seen[key] = c
                out.append(np.clip(seen[key] * rgb([p.tint] * 3 if isinstance(p.tint, (int, float)) else p.tint), 0, 1))
            p.shade = out
        self._joined()

    def _joined(self):
        """Where a short piece of wall (over a door, under a window) meets a taller one beside it, it takes the shade the
        taller one has at that height, so the two read as one wall."""
        edges = {}
        for p in self.polys:
            n = _normal(p.pts)
            if abs(n[1]) > 0.1:
                continue
            for i, q in enumerate(p.pts):
                w, j = p.pts[(i + 1) % len(p.pts)], (i + 1) % len(p.pts)
                if abs(q[0] - w[0]) + abs(q[2] - w[2]) < 0.002 and abs(q[1] - w[1]) > 0.05:
                    key = (round(q[0], 2), round(q[2], 2), round(n[0], 1), round(n[2], 1), p.inside)
                    edges.setdefault(key, []).append((abs(q[1] - w[1]), q[1], w[1], p, i, j))
        for some in edges.values():
            some.sort(key=lambda e: -e[0])
            for _, _, _, p, i, j in some[1:]:
                for v in (i, j):
                    y = p.pts[v][1]
                    for _, y0, y1, r, a, c in some:
                        if r is p:
                            break
                        if min(y0, y1) + 0.01 < y < max(y0, y1) - 0.01 and r.tint == p.tint:
                            t = (y - y0) / (y1 - y0)
                            p.shade[v] = np.array(r.shade[a]) * (1 - t) + np.array(r.shade[c]) * t
                            break

    @staticmethod
    def _apart(polys):
        """Two faces of different things that share an edge and run along it the same way look like one face turned over
        (tools/model_holes.py). Each is right as it is: one of them is moved a third of a millimetre out."""
        for _ in range(6):
            edges, moved = {}, set()
            for i, p in enumerate(polys):
                k = [tuple(int(round(c / 1e-4)) for c in q) for q in p.pts]
                for a, b in zip(k, k[1:] + k[:1]):
                    if a != b:
                        edges.setdefault((a, b), []).append(i)
            for (a, b), f in edges.items():
                if len(f) > 1 and (b, a) not in edges:
                    moved.update(f[1:])
            if not moved:
                return
            for i in moved:
                n = _normal(polys[i].pts) * 0.00034
                polys[i].pts = [tuple(np.array(q) + n) for q in polys[i].pts]

    def _object(self, name, polys, sheet, png, tints):
        self._apart(polys)
        import bpy
        roles, verts, faces, uvs, cols, slots = [], [], [], [], [], []
        W, H = sheet.w, sheet.h
        for p in polys:
            i, n = len(verts), len(p.pts)
            if p.role not in roles:
                roles.append(p.role)
            verts += [(q[0], -q[2], q[1]) for q in p.pts]
            lum = [float(c.sum()) for c in p.shade]
            if n == 4 and abs(lum[0] - lum[2]) > abs(lum[1] - lum[3]):
                tri = [(0, 1, 3), (1, 2, 3)]
            else:
                tri = [(0, k, k + 1) for k in range(1, n - 1)]
            for t in tri:
                faces.append([i + k for k in t])
                slots.append(roles.index(p.role))
                uvs += [(p.uv[k][0] / W, 1 - p.uv[k][1] / H) for k in t]
                cols += [p.shade[k] for k in t]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        layer = mesh.uv_layers.new(name="UVMap")
        shade = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        for i, (u, c) in enumerate(zip(uvs, cols)):
            layer.data[i].uv = u
            shade.data[i].color_srgb = (*[float(x) for x in c], 1.0)
        mesh.color_attributes.active_color = shade
        mesh.polygons.foreach_set("material_index", slots)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        image = bpy.data.images.load((sheet.hand if sheet.hand else png), check_existing=True)
        for role in roles:
            obj.data.materials.append(op.painted_material(role, image, (tints or {}).get(role)))
        return obj

    def _unflicker(self, step=0.004, rounds=5):
        """Where two seen faces lie in one place and look the same way, the smaller stands a few millimetres proud,
        so the two no longer flicker. Only the painted faces move: the solid shape, its doors and floors are not touched."""
        def cut(poly, a, b):
            side = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for p in poly]
            out = []
            for i, p in enumerate(poly):
                j = (i + 1) % len(poly)
                if side[i] >= 0:
                    out.append(p)
                if side[i] * side[j] < 0:
                    t = side[i] / (side[i] - side[j])
                    out.append(tuple(p[k] + t * (poly[j][k] - p[k]) for k in (0, 1)))
            return out

        def area(p):
            return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2

        for _ in range(rounds):
            planes = {}
            for p in self.polys:
                n = _normal(p.pts)
                n = n / np.linalg.norm(n)
                drop = int(np.argmax(np.abs(n)))
                flat = [tuple(float(q[k]) for k in range(3) if k != drop) for q in p.pts]
                flat = flat if area(flat) > 0 else flat[::-1]
                tris = [[flat[0], flat[i], flat[i + 1]] for i in range(1, len(flat) - 1)]
                planes.setdefault(tuple(np.round(n, 2) + 0.0), []).append((float(np.dot(n, p.pts[0])), abs(area(flat)), n, tris, p))
            lift = {}
            for group in planes.values():
                group.sort(key=lambda g: g[0])
                for i, a in enumerate(group):
                    for b in group[i + 1:]:
                        if b[0] - a[0] > 0.002:
                            break
                        over = 0.0
                        for s in a[3]:
                            for t in b[3]:
                                c = s if area(s) > 0 else s[::-1]
                                t = t if area(t) > 0 else t[::-1]
                                for j in range(3):
                                    c = cut(c, t[j - 1], t[j]) if c else c
                                over += abs(area(c)) if len(c) > 2 else 0.0
                        if over > 0.002:
                            small = a if a[1] <= b[1] else b
                            lift[id(small[4])] = (small[4], small[2])
            if not lift:
                return
            for p, n in lift.values():
                p.pts = [tuple(float(q[k] + step * n[k]) for k in range(3)) for q in p.pts]

    def finish(self, notes, tints=None, shots=(("front", 35, 14), ("back", 205, 18)), middle=None, zoom=1.0, far=None, far_size=(512, 256), inside="inside", tint_at=None, eyes=()):
        """Everything after the last shape: paint, shade, the .glb and its record, the two pictures, the far model."""
        import bpy
        import oc_build as oc
        png = os.path.join(ROOT, "art", "data", self.name + "_sheet.png")
        self.tints = tints or {}
        self._collect()
        self._split()
        used = sum((r.w + (0 if r.wrap else 16)) * (r.h + 16) for r in self.sheet.pieces) / self.sheet.w
        self.sheet.save(png)
        self.bake(tint_at=tint_at)
        if getattr(self, "unflicker", False):
            self._unflicker()
        seen = [self._object(self.name, [p for p in self.polys if not p.inside], self.sheet, png, tints)]
        if any(p.inside for p in self.polys):
            seen.append(self._object(inside, [p for p in self.polys if p.inside], self.sheet, png, tints))
        self.seen.bm.free()
        bpy.data.objects.remove(self.seen.obj)
        self.solid.finish()
        self.solid.obj.data.materials.clear()
        rec = op.export_painted(self.name, ROOT, notes)
        P = np.array([q for p in self.polys for q in p.pts])
        lo, hi = P.min(axis=0), P.max(axis=0)
        amend(self.name, size_m=[round(float(v), 3) for v in (hi[0] - lo[0], hi[2] - lo[2], hi[1])],
              triangles_outside=len(seen[0].data.polygons), triangles_inside=len(seen[1].data.polygons) if len(seen) > 1 else 0)
        print("OC_BUILD   outside %d, inside %d; %d faces nobody sees left out; sheet %d of %d rows; solid %d" % (
            len(seen[0].data.polygons), len(seen[1].data.polygons) if len(seen) > 1 else 0, getattr(self, "culled", 0), used, self.sheet.h, rec["triangles_solid"]))
        self.solid.obj.hide_render = True
        mid = middle or tuple((lo + hi) / 2)
        picture(self.name, mid, max(hi[0] - lo[0], hi[2] - lo[2], (hi[1]) * 1.3) * zoom, shots, eyes)
        if far:
            f = Far(self, far_size)
            far(f)
            f.write(self.name + "_far")


def amend(name, **more):
    import json
    path = os.path.join(ROOT, "art", "data", name + ".json")
    with open(path, encoding="utf-8") as f:
        rec = json.load(f)
    rec.update(more)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)


# ---------------------------------------------------------------- the far model
class Far:
    """A few plain shapes, each face wearing a picture of the near model taken square on where the face is."""

    def __init__(self, b, size):
        self.b, self.size, self.polys = b, size, []
        P = np.array([q for p in b.polys if not p.inside for q in p.pts])
        self.lo, self.hi = P.min(axis=0), P.max(axis=0)

    def poly(self, pts, look=None, deep=1.6, proud=1.3):
        """A flat face. deep, proud: how far behind and in front of it (metres) the near model still belongs to it."""
        pts = [tuple(float(c) for c in p) for p in pts]
        if look is not None and np.dot(_normal(pts), look) < 0:
            pts = pts[::-1]
        self.polys.append((pts, deep, proud))

    def box(self, x0, x1, y0, y1, z0, z1, sides="nsewu", **k):
        for w in sides:
            a = {"s": (x0, x1, y0, y1, z1), "n": (x0, x1, y0, y1, z0), "e": (z0, z1, y0, y1, x1), "w": (z0, z1, y0, y1, x0), "u": (x0, x1, z0, z1, y1), "d": (x0, x1, z0, z1, y0)}[w]
            self.poly(self.b.corners(w, *a), **k)

    def ridge(self, x0, x1, z0, z1, eave, top, along="x", at=None, hip0=0.0, hip1=0.0, ends=True):
        """A roof over a rectangle: ridge along x or z, `at` its place across, hip0 and hip1 how far its ends lean in."""
        if along == "x":
            at = (z0 + z1) / 2 if at is None else at
            a, b = (x0 + hip0, top, at), (x1 - hip1, top, at)
            self.poly([(x0, eave, z1), (x1, eave, z1), b, a], (0, 1, 1))
            self.poly([(x1, eave, z0), (x0, eave, z0), a, b], (0, 1, -1))
            if ends:
                self.poly([(x0, eave, z0), (x0, eave, z1), a], (-1, 0, 0))
                self.poly([(x1, eave, z1), (x1, eave, z0), b], (1, 0, 0))
        else:
            at = (x0 + x1) / 2 if at is None else at
            a, b = (at, top, z0 + hip0), (at, top, z1 - hip1)
            self.poly([(x1, eave, z1), (x1, eave, z0), a, b], (1, 1, 0))
            self.poly([(x0, eave, z0), (x0, eave, z1), b, a], (-1, 1, 0))
            if ends:
                self.poly([(x0, eave, z1), (x1, eave, z1), b], (0, 0, 1))
                self.poly([(x1, eave, z0), (x0, eave, z0), a], (0, 0, -1))

    def _frame(self, pts):
        """The axes a far face is painted square on to: metres along it, metres up it, metres out of it."""
        n = _normal(pts)
        if abs(n[1]) > 0.97:
            R = np.array([1.0, 0, 0]) - n * n[0]
            R /= np.linalg.norm(R)
            return R, np.cross(n, R), n
        R = np.cross((0, 1.0, 0), n)
        R /= np.linalg.norm(R)
        return R, np.cross(n, R), n

    def _patch(self, pts, w, h, small, deep, proud):
        """What the near model shows where this far face is, w x h pixels: only what lies close to the face counts, so a
        tower does not paint itself on the roof behind it."""
        q = 2
        W, H = w * q, h * q
        R, V, L = self._frame(pts)
        F = np.array(pts)
        lo = np.array([(F @ R).min(), (F @ V).min()])
        span = np.maximum(np.array([(F @ R).max(), (F @ V).max()]) - lo, 1e-3)
        n = _normal(F)
        self.seen_lit = np.zeros((H, W), np.int32)
        img, depth, dark = np.zeros((H, W, 3), np.float32), np.full((H, W), -1e9, np.float32), np.zeros((H, W), bool)
        sh, sw = small.shape[:2]
        flat = lambda gx, gy: (n @ F[0] - (gx / W * span[0] + lo[0]) * (n @ R) - ((H - gy) / H * span[1] + lo[1]) * (n @ V)) / (n @ L)
        for p, P, m in self.near:
            if m @ L < 0.2:
                continue
            X, Y, Z = (P @ R - lo[0]) / span[0] * W, H - (P @ V - lo[1]) / span[1] * H, P @ L
            if X.max() < 0 or Y.max() < 0 or X.min() > W or Y.min() > H:
                continue
            tint = rgb(self.b.tints[p.role]) if p.role in self.b.tints else np.ones(3, np.float32)
            C, UV = np.array(p.shade), np.array(p.uv)
            for k in range(1, len(P) - 1):
                t = [0, k, k + 1]
                x, y = X[t], Y[t]
                c0, c1, r0, r1 = max(0, int(x.min())), min(W, int(x.max()) + 1), max(0, int(y.min())), min(H, int(y.max()) + 1)
                d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if c1 <= c0 or r1 <= r0 or abs(d) < 1e-9:
                    continue
                gx, gy = np.meshgrid(np.arange(c0, c1) + 0.5, np.arange(r0, r1) + 0.5)
                l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
                l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
                l2 = 1 - l0 - l1
                on = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
                z = l0 * Z[t[0]] + l1 * Z[t[1]] + l2 * Z[t[2]]
                off = z - flat(gx, gy)
                dark[r0:r1, c0:c1] |= on & ((off <= -deep) | p.inside) & (off < 0.2)   # a way in: dark from out there
                if p.inside:
                    continue
                on &= (off < proud) & (off > -deep) & (z > depth[r0:r1, c0:c1])
                if not on.any():
                    continue
                u = (l0 * UV[t[0], 0] + l1 * UV[t[1], 0] + l2 * UV[t[2], 0])[on]
                v = (l0 * UV[t[0], 1] + l1 * UV[t[1], 1] + l2 * UV[t[2], 1])[on]
                c = (l0[..., None] * C[t[0]] + l1[..., None] * C[t[1]] + l2[..., None] * C[t[2]])[on]
                img[r0:r1, c0:c1][on] = small[np.clip(v.astype(int), 0, sh - 1), u.astype(int) % sw] * c * tint
                self.seen_lit[r0:r1, c0:c1][on] = self.lit[np.clip(v.astype(int), 0, sh - 1), u.astype(int) % sw]
                depth[r0:r1, c0:c1][on] = z[on]
        has = depth > -1e8
        hole = dark & ~has
        if has.any() and hole.sum() < 0.35 * hole.size:
            img[hole] = rgb("#2c2824")
            has = has | hole
        for axis in (0, 1):                                                 # nothing there: the nearest paint runs on
            for back in (False, True):
                A, B = (img, has) if axis == 0 else (img.transpose(1, 0, 2), has.T)
                if back:
                    A, B = A[::-1], B[::-1]
                for i in range(1, len(A)):
                    g = ~B[i] & B[i - 1]
                    A[i][g], B[i][g] = A[i - 1][g], True
        return img.reshape(h, q, w, q, 3).mean(axis=(1, 3))

    def _windows(self, rect):
        """The lit windows on the patch just painted, as boxes in the far image."""
        a, out = self.seen_lit[::2, ::2].copy(), []
        for y0, x0 in zip(*np.nonzero(a)):
            k = a[y0, x0]
            if not k:
                continue
            todo, box = [(y0, x0)], [x0, y0, x0, y0]
            a[y0, x0] = 0
            while todo:
                y, x = todo.pop()
                box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
                for j, i in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= j < a.shape[0] and 0 <= i < a.shape[1] and a[j, i] == k:
                        a[j, i] = 0
                        todo.append((j, i))
            if box[2] > box[0] and box[3] > box[1]:
                out.append([int(rect[0] + box[0]), int(rect[1] + box[1]), int(rect[0] + box[2] + 1), int(rect[1] + box[3] + 1)])
        return out

    def _near_lit(self, shape):
        """The near sheet with each window that may light at night marked by its number."""
        path = os.path.join(ROOT, "art", "data", self.b.name + "_lit.json")
        marks = np.zeros(shape, np.int32)
        if self.b.sheet.lamps and os.path.exists(path):
            for i, (x0, y0, x1, y1) in enumerate(json.load(open(path, encoding="utf-8"))["models"][self.b.name]["lit"]["windows"]):
                marks[y0:y1, x0:x1] = i + 1
        return marks

    def write(self, name):
        import oc_build as oc
        small = self.b.sheet.small()
        self.lit, windows = self._near_lit(small.shape[:2]), []
        self.near = [(p, np.array(p.pts), _normal(p.pts)) for p in self.b.polys]
        sizes = []
        for f in self.polys:
            R, V, _ = self._frame(f[0])
            F = np.array(f[0])
            sizes.append((np.ptp(F @ R), np.ptp(F @ V)))
        for ppm in np.geomspace(24, 2, 60):                                 # as sharp as the sheet has room for
            sheet = Sheet(*self.size, ss=1)
            patches = [sheet.place(max(4, int(round(a * ppm))), max(4, int(round(b * ppm))), max(a, 1e-3), max(b, 1e-3)) for a, b in sizes]
            try:
                sheet.pack()
                break
            except ValueError:
                pass
        polys = []
        for (pts, deep, proud), r in zip(self.polys, patches):
            r.px[:] = self._patch(pts, r.w, r.h, small, deep, proud)
            windows += self._windows(r.rect)
            R, V, _ = self._frame(pts)
            F = np.array(pts)
            a, b = F @ R, F @ V
            x, y, w, h = r.rect
            uv = [(x + 0.5 + (q - a.min()) / max(np.ptp(a), 1e-6) * (w - 1), y + h - 0.5 - (t - b.min()) / max(np.ptp(b), 1e-6) * (h - 1)) for q, t in zip(a, b)]
            p = Poly(pts, uv, 1.0, "painted")
            p.shade = [np.ones(3)] * len(pts)
            polys.append(p)
        png = os.path.join(ROOT, "art", "data", name + "_sheet.png")
        sheet.save(png)
        if windows:
            with open(png.replace("_sheet.png", "_lit.json"), "w", encoding="utf-8") as f:
                json.dump({"models": {name: {"lit": {"image": [sheet.w * 4, sheet.h * 4], "share": 0.6, "lamp": "#ffd08a", "power": 1.4,
                                                              "windows": [[4 * v for v in q] for q in windows]}}}}, f)
                f.write("\n")
            print("OC_BUILD   %d lit windows listed for %s" % (len(windows), name))
        oc.reset()
        self.b._object(name, polys, sheet, png, None)
        op.export_painted(name, ROOT, "The far copy of %s: plain shapes, each wearing what the near model shows in its place. No solid shape." % self.b.name)
        if os.environ.get("OC_FAR"):
            m, d = (self.lo + self.hi) / 2, self.hi - self.lo
            picture(name, tuple(m), max(d[0], d[2]), (("front", 35, 14), ("back", 205, 18)), folder=os.path.join(ROOT, ".test", "qa"))


# ---------------------------------------------------------------- pictures
def picture(name, middle, span, shots, eyes=(), folder=None, size=(960, 640)):
    """The model in the game's daylight (as art/look_test.py lights it) on plain grass: art/data/<name>_<shot>.png."""
    import bpy
    from mathutils import Vector
    import oc_build as oc

    def lin(c):
        return [oc._linear(v) for v in c]
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 24
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *size, 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("day")
    s.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    out, fill, sky, mixer, path = (t.nodes.new(n) for n in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeLightPath"))
    fill.inputs["Color"].default_value = (*lin((0.52, 0.56, 0.64)), 1)
    sky.inputs["Color"].default_value = (*lin((0.60, 0.69, 0.78)), 1)
    t.links.new(path.outputs["Is Camera Ray"], mixer.inputs["Fac"])
    t.links.new(fill.outputs[0], mixer.inputs[1])
    t.links.new(sky.outputs[0], mixer.inputs[2])
    t.links.new(mixer.outputs[0], out.inputs["Surface"])
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.color, d.angle = math.pi, (1.0, 0.97, 0.90), math.radians(0.5)
    sun = bpy.data.objects.new("sun", d)
    s.collection.objects.link(sun)
    for m in bpy.data.materials:
        if not (m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)):
            continue
        nt = m.node_tree
        p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if any(n.type == "VERTEX_COLOR" for n in nt.nodes):
            continue
        was = p.inputs["Base Color"].links[0].from_socket
        v, x = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs["Factor"].default_value = 1.0
        nt.links.new(was, x.inputs["A"])
        nt.links.new(v.outputs["Color"], x.inputs["B"])
        nt.links.new(x.outputs["Result"], p.inputs["Base Color"])
    me = bpy.data.meshes.new("land")
    me.from_pydata([(-900, -900, -0.01), (900, -900, -0.01), (900, 900, -0.01), (-900, 900, -0.01)], [], [(0, 1, 2, 3)])
    land = bpy.data.objects.new("land", me)
    me.materials.append(oc.mat("land_for_picture", "#7a8560"))
    s.collection.objects.link(land)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.clip_end, cam.data.clip_start = 3000, 0.05
    mid = Vector(bl(middle))

    def shoot(label, eye, to, lens, where, yaw):
        p, y = math.radians(-50), yaw
        go = Vector((-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)))
        sun.rotation_euler = go.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.location = eye
        cam.rotation_euler = (to - eye).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = os.path.join(where, "%s_%s.png" % (name, label))
        bpy.ops.render.render(write_still=True)
    data = folder or os.path.join(ROOT, "art", "data")
    for shot in shots:
        label, turn, lift = shot[:3]
        k = shot[3] if len(shot) > 3 else 1.0
        a, e = math.radians(turn), math.radians(lift)
        off = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        shoot(label, mid + off * span * 1.62 * k, mid, 50, data, a - math.radians(38))
    qa = os.path.join(ROOT, ".test", "qa")
    os.makedirs(qa, exist_ok=True)
    if os.environ.get("OC_EYES") and eyes:
        fill.inputs["Strength"].default_value = 1.35                         # the pictures from indoors are only for checking
        for i, (x, y, z, yaw) in enumerate(eyes):                            # yaw 0 looks north (-z), 90 east
            r = math.radians(yaw)
            e = Vector((x, -z, y))
            shoot("eye%d" % i, e, e + Vector((math.sin(r), math.cos(r), -0.06)), 21, qa, 0.6)


# ---------------------------------------------------------------- what schools and halls are furnished with
def leggy(r, wood, leg, top=0.10, legs=0.10, seat=None, shelf=0.0):
    """The side of a desk, a table or a chair, painted as if you saw through under it: legs, and the dark behind them."""
    r.fill("#2b241d")
    r.fill("#3b3229", r.box(0, 0, r.mw, r.mh * 0.25), 0.7)
    k = r.mw * legs
    for x in (0, r.mw - k):
        r.fill(leg, r.box(x, 0, x + k, r.mh))
        r.light(r.box(x, 0, x + k * 0.35, r.mh), "#ffffff", 0.18)
    r.fill(wood, r.box(0, r.mh * (1 - top), r.mw, r.mh))
    r.light(r.box(0, r.mh * 0.97, r.mw, r.mh), "#ffffff", 0.25)
    r.shade(r.box(k, r.mh * (1 - top) - 0.05, r.mw - k, r.mh * (1 - top)), op.NIGHT, 0.6)
    if shelf:
        r.fill(mix(wood, "#000000", 0.25), r.box(k, r.mh * shelf, r.mw - k, r.mh * (1 - top)))


def desktop(r, wood, inkwell=False, paper=True):
    boards(r, wood, r.mh / 4, gap=0.3, vary=0.04)
    r.raised(0, 0, r.mw, r.mh, 0.02)
    if paper:
        r.fill("#ece6d2", r.poly([(r.mw * 0.24, r.mh * 0.18), (r.mw * 0.52, r.mh * 0.24), (r.mw * 0.48, r.mh * 0.80), (r.mw * 0.20, r.mh * 0.74)]))
        for k in range(4):
            r.shade(r.line(r.mw * 0.26, r.mh * (0.34 + 0.1 * k), r.mw * 0.44, r.mh * (0.37 + 0.1 * k), 0.012), "#4a5a7a", 0.6)
        r.fill("#a8432f", r.box(r.mw * 0.66, r.mh * 0.30, r.mw * 0.86, r.mh * 0.62))
    if inkwell:
        r.fill("#1c1a1c", r.oval(r.mw * 0.88, r.mh * 0.84, 0.03, 0.03))


class Desks:
    """Pupils' desks and chairs: a body whose sides are painted with legs, a painted top; 22 triangles the pair."""

    def __init__(self, b, wood="#a77a48", seat="#8a5f38", leg="#2a2d30", w=0.7, inkwell=False, px=44):
        self.b, self.w = b, w
        self.top, self.front, self.side = b.piece(w, 0.5, px, name="desk top"), b.piece(w, 0.72, px * 0.7, name="desk front"), b.piece(0.5, 0.72, px * 0.7, name="desk side")
        desktop(self.top, wood, inkwell)
        leggy(self.front, wood, leg, 0.24, 0.07)
        leggy(self.side, wood, leg, 0.24, 0.10)
        self.sside, self.sback, self.seat = b.piece(0.4, 0.44, px * 0.7, name="chair legs"), b.piece(0.4, 0.42, px * 0.8, name="chair back"), b.plain(seat)
        leggy(self.sside, seat, leg, 0.12, 0.10)
        self.sback.fill("#3a3129")
        for y in (0.26, 0.05):
            self.sback.fill(seat, self.sback.box(0, y, 0.4, y + 0.14))
            self.sback.light(self.sback.box(0, y + 0.12, 0.4, y + 0.14), "#ffffff", 0.3)
        for x in (0, 0.35):
            self.sback.fill(mix(seat, "#000000", 0.2), self.sback.box(x, 0, x + 0.05, 0.42))
        self.name = "chair_seat"
        b.paint(self.name, self.seat)

    def desk(self, x, y, z, way, chair=True):
        dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
        s = (self.w, 0.72, 0.5) if dz else (0.5, 0.72, self.w)
        pics = {"n": self.front if dz else self.side, "s": self.front if dz else self.side, "e": self.side if dz else self.front, "w": self.side if dz else self.front, "u": self.top}
        self.b.block((x, y + 0.36, z), s, self.name, pics=pics)
        self.b.hit((x, y + 0.36, z), s)
        if chair:
            self.chair(x - dx * 0.52, y, z - dz * 0.52, way, near=True)

    def chair(self, x, y, z, way, near=False):
        """A chair looking `way`. Not solid: a player walks through a row."""
        dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
        p = self.sside
        self.b.block((x, y + 0.22, z), (0.4, 0.44, 0.4), self.name, pics={"n": p, "s": p, "e": p, "w": p}, sides="nsewu".replace(way, "") if near else "nsewu")
        bx, bz = x - dx * 0.2, z - dz * 0.2
        for side in (way, {"n": "s", "s": "n", "e": "w", "w": "e"}[way]):
            a = (bx - 0.2, bx + 0.2, y + 0.44, y + 0.86, bz) if dz else (bz - 0.2, bz + 0.2, y + 0.44, y + 0.86, bx)
            self.b.show(side, *a, self.sback)

    def room(self, rect, y, board, picture, cols, rows, skip=(), first=2.7, pitch=1.45, off=0.0, teacher=None, high=1.5, low=0.85):
        """Desks in rows looking at a blackboard (a picture) on the "n", "s", "e" or "w" wall, and the teacher's desk."""
        x0, x1, z0, z1 = rect
        dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[board]
        across = (x1 - x0) if dz else (z1 - z0)
        ca = (x0 + x1) / 2 if dz else (z0 + z1) / 2
        at = {"n": z0, "s": z1, "e": x1, "w": x0}[board]
        sign = dz or dx
        face = {"n": "s", "s": "n", "e": "w", "w": "e"}[board]
        bw = min(across * 0.6, picture.mw)
        self.b.show(face, ca - 0.2 - bw / 2, ca - 0.2 + bw / 2, y + low, y + low + high, at - sign * 0.03, picture)

        def spot(a, d):
            return (a, at - sign * d) if dz else (at - sign * d, a)
        if teacher:
            x, z = spot(ca + across * 0.28, 1.25)
            s = (1.4, 0.76, 0.7) if dz else (0.7, 0.76, 1.4)
            self.b.block((x, y + 0.38, z), s, teacher, solid=True)
            x, z = spot(ca + across * 0.28, 0.6)
            self.chair(x, y, z, face)
        span = across - 2.4
        for i in range(cols):
            for j in range(rows):
                if (i, j) not in skip:
                    x, z = spot(ca + off + (span * (i / (cols - 1) - 0.5) if cols > 1 else 0.0), first + j * pitch)
                    self.desk(x, y, z, board)


def blackboard(r, words=(), colour="#2f3b36", frame="#6b4a2c", chalk="#dfe3da", sums=True):
    r.fill(frame)
    r.raised(0, 0, r.mw, r.mh, 0.03)
    e = 0.07
    m = r.box(e, e + 0.05, r.mw - e, r.mh - e)
    r.fill(colour, m)
    r.fill(mix(colour, chalk, 0.35), m * r.noise(0.8, 0.4) ** 2, 0.5)
    y = r.mh - 0.22
    for w in words:
        size = min(0.20, (r.mw - 0.6) / (len(w) * 0.9))
        r.letters(w, r.mw * 0.42, y - size, size, chalk, thick=0.14, thin=0.12, serif=False, wobble=0.03, alpha=0.85)
        y -= size + 0.12
    if sums:
        for _ in range(int(r.mw * 3)):
            x, q = r.rng.uniform(0.2, r.mw - 0.5), r.rng.uniform(0.2, max(0.25, y - 0.05))
            r.fill(chalk, r.line(x, q, x + r.rng.uniform(0.06, 0.3), q + r.rng.uniform(-0.02, 0.03), 0.018), 0.6)
    r.fill(mix(frame, "#ffffff", 0.2), r.box(0, 0.05, r.mw, 0.10))
    for x in (0.4, 0.9, 1.5):
        r.fill(chalk, r.box(x * r.mw / 2.5, 0.10, x * r.mw / 2.5 + 0.10, 0.125))


def coats(r, wall="#6f8070", colours=("#b5532f", "#474c58", "#d8a23c", "#6f9bb0", "#5b3a22", "#8a3346", "#e4dcc6"), full=0.65, rail="#7d5633"):
    """Pegs with children's coats and bags, on a wall painted `wall`."""
    r.fill(wall)
    r.fill(rail, r.box(0, r.mh - 0.16, r.mw, r.mh - 0.03))
    r.shade(r.box(0, r.mh - 0.20, r.mw, r.mh - 0.16), op.NIGHT, 0.5)
    n = int(r.mw / 0.34)
    for i in range(n):
        x = (i + 0.5) * r.mw / n
        r.fill("#2a2d30", r.box(x - 0.015, r.mh - 0.14, x + 0.015, r.mh - 0.08))
        if r.rng.random() > full:
            continue
        c = colours[int(r.rng.integers(len(colours)))]
        L, w = r.rng.uniform(0.5, 0.85), r.rng.uniform(0.12, 0.17)
        top = r.mh - 0.12
        shape = r.poly([(x - 0.04, top), (x + 0.04, top), (x + w, top - 0.16), (x + w * 1.1, top - L), (x - w * 1.05, top - L), (x - w, top - 0.16)])
        r.shade(np.roll(shape, 6, 1), op.NIGHT, 0.35)
        r.fill(c, shape)
        r.shade(shape * (0.5 + 0.5 * np.sin((r.X - x) * 60)), op.NIGHT, 0.25)
        r.fill(mix(c, "#ffffff", 0.3), shape * r.box(x - 0.012, 0, x + 0.012, top), 0.7)


def books(r, case="#7d5633", rows=3, tones=("#b5532f", "#6f8070", "#d8a23c", "#474c58", "#8a3346", "#e0d4b4", "#3f6e7a", "#7a5a3c")):
    """A bookcase's side: shelves and spines."""
    r.fill(case)
    r.mottle(0.1, 0.7, 0.08)
    h = (r.mh - 0.12) / rows
    for j in range(rows):
        y = 0.08 + j * h
        r.fill("#241a12", r.box(0.05, y, r.mw - 0.05, y + h - 0.05))
        x = 0.07
        while x < r.mw - 0.12:
            if r.rng.random() < 0.08:
                x += r.rng.uniform(0.08, 0.25)
                continue
            w, t = r.rng.uniform(0.025, 0.06), r.rng.uniform(0.62, 0.92) * (h - 0.05)
            c = tones[int(r.rng.integers(len(tones)))]
            r.fill(mix(c, "#000000", r.rng.uniform(0, 0.25)), r.box(x, y, min(x + w, r.mw - 0.06), y + t))
            r.fill(mix(c, "#ffffff", 0.5), r.box(x, y + t * 0.7, min(x + w, r.mw - 0.06), y + t * 0.78), 0.7)
            x += w + 0.006
        r.light(r.box(0.05, y - 0.03, r.mw - 0.05, y), "#fff0d0", 0.3)


def clock(r, face="#f1ead6", rim="#c9bfa8", ink="#2a2420", at=(10, 9), numerals=True):
    """A round clock face; what is outside the ring is never seen."""
    k = r.mw / 2
    r.fill(rim)
    r.fill(mix(rim, "#000000", 0.45), r.oval(k, k, k * 0.90, k * 0.90))
    r.fill(face, r.oval(k, k, k * 0.84, k * 0.84))
    r.shade(r.oval(k, k, k * 0.84, k * 0.84) * ramp(r.Y, k, 2 * k), op.STAIN, 0.25)
    for i in range(12):
        a = math.tau * i / 12
        q = 0.60 if i % 3 == 0 else 0.68
        r.fill(ink, r.line(k + math.sin(a) * k * q, k + math.cos(a) * k * q, k + math.sin(a) * k * 0.77, k + math.cos(a) * k * 0.77, k * (0.09 if i % 3 == 0 else 0.05)))
    h, m = at
    for a, L, w in ((math.tau * (h % 12 + m / 60) / 12, 0.44, 0.10), (math.tau * m / 60, 0.66, 0.065)):
        r.fill(ink, r.line(k - math.sin(a) * k * 0.12, k - math.cos(a) * k * 0.12, k + math.sin(a) * k * L, k + math.cos(a) * k * L, k * w))


def pinned(r, base="#b9925c", n=7, tones=("#d8a23c", "#b23a33", "#6fa08c", "#7fa65a", "#efe8d6", "#6f9bb0")):
    """A pin board with the children's pictures on it."""
    r.fill("#6b4a2c")
    r.fill(base, r.box(0.04, 0.04, r.mw - 0.04, r.mh - 0.04))
    r.mottle(0.06, 0.06, 0.10)
    for i in range(n):
        w, h = r.rng.uniform(0.22, 0.40), r.rng.uniform(0.22, 0.36)
        x, y = 0.08 + (i + r.rng.uniform(0, 0.3)) * (r.mw - 0.5) / n, r.rng.uniform(0.08, max(0.09, r.mh - h - 0.08))
        r.shade(r.box(x + 0.02, y - 0.02, x + w + 0.02, y + h - 0.02), op.NIGHT, 0.4)
        r.fill("#efe8d6", r.box(x, y, x + w, y + h))
        c = tones[int(r.rng.integers(len(tones)))]
        k = int(r.rng.integers(3))
        if k == 0:
            r.fill(c, r.oval(x + w / 2, y + h * 0.55, w * 0.28, h * 0.28))
            r.fill("#7fa65a", r.box(x, y, x + w, y + h * 0.2))
        elif k == 1:
            r.fill(c, r.poly([(x + w * 0.2, y + h * 0.15), (x + w * 0.8, y + h * 0.15), (x + w * 0.8, y + h * 0.55), (x + w * 0.5, y + h * 0.85), (x + w * 0.2, y + h * 0.55)]))
        else:
            for j in range(4):
                r.fill(tones[j], r.line(x + w * 0.1, y + h * (0.2 + 0.18 * j), x + w * 0.9, y + h * (0.25 + 0.16 * j), 0.03))


def signboard(r, text, colour="#efe8d6", ink="#3a2a22", edge=None, second="", thick=0.22, serif=True, worn=0.3):
    """A board with a name on it, as big as the text allows."""
    r.fill(colour)
    r.mottle(0.9, 0.3, 0.06)
    r.raised(0, 0, r.mw, r.mh, min(0.04, r.mh * 0.07), a=0.5)
    if edge:
        e = r.mh * 0.08
        r.fill(edge, np.maximum(r.box(e, e, r.mw - e, r.mh - e) - r.box(1.7 * e, 1.7 * e, r.mw - 1.7 * e, r.mh - 1.7 * e), 0))
    share = 0.40 if second else 0.52
    widths = sum(op.GLYPH_W.get(c, 0.62) + 0.24 for c in text)
    size = min(r.mh * share, (r.mw * 0.90) / max(widths, 1))
    y = (r.mh - size) / 2 if not second else r.mh * 0.44
    r.letters(text, r.mw / 2, y, size, ink, thick=thick, thin=0.12, gap=0.24, serif=serif)
    if second:
        widths = sum(op.GLYPH_W.get(c, 0.62) + 0.3 for c in second)
        k = min(r.mh * 0.20, (r.mw * 0.8) / widths)
        r.letters(second, r.mw / 2, r.mh * 0.14, k, ink, thick=0.18, thin=0.13, gap=0.3, serif=False)
    if worn:
        for _ in range(int(r.mw * 1.2) + 1):
            r.drip(r.rng.uniform(0.05, r.mw), r.mh, r.rng.uniform(0.3, 0.9) * r.mh, r.rng.uniform(0.02, 0.06), op.STAIN, worn)


def panel_door(r, colour="#5b3a22", glass=True, kick=op.BRASS, panels=2):
    """One door leaf the size of the piece."""
    op.door(r, 0.0, 0.0, r.mw, r.mh, colour, glass=glass, lights=False)
    if kick != op.BRASS:
        r.fill(kick, r.box(0.06, 0, r.mw - 0.06, 0.16))


def hoop(b, x, z, way, board, iron, orange, h=3.05, post=False, deep=0.7):
    """A basketball hoop on a wall (or on a post), looking `way`. board: a picture of the backboard."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
    back = {"n": "s", "s": "n", "e": "w", "w": "e"}[way]
    b.block((x, h + 0.35, z), (0.06 if dx else 1.8, 1.05, 0.06 if dz else 1.8), iron, pics={way: board, back: board})
    cx, cz = x + dx * 0.4, z + dz * 0.4
    ring = [(math.cos(math.tau * i / 6), math.sin(math.tau * i / 6)) for i in range(7)]
    for (c0, s0), (c1, s1) in zip(ring, ring[1:]):
        for y, look in ((h, (0, 1, 0)), (h - 0.02, (0, -1, 0))):
            b.poly([(cx + k * c, y, cz + k * s) for k, c, s in ((0.20, c0, s0), (0.27, c0, s0), (0.27, c1, s1), (0.20, c1, s1))], orange, look=look)
    if post:
        b.post(x - dx * 0.8, z - dz * 0.8, 0.0, h, 0.16, iron)
        b.beam((x - dx * 0.8, h - 0.1, z - dz * 0.8), (x, h + 0.35, z), 0.12, 0.12, b.m[iron])
    else:
        b.beam((x, h + 0.3, z), (x - dx * deep, h + 0.6, z - dz * deep), 0.1, 0.1, b.m[iron])


def flagpole(b, x, z, h, steel, flag, flip=1):
    b.block((x, h / 2, z), (0.10, h, 0.10), steel, sides="nsew")
    b.block((x, h + 0.06, z), (0.18, 0.18, 0.18), steel)
    b.hit((x, h / 2, z), (0.16, h, 0.16))
    q = [(x + 0.05, h - 1.2, z), (x + 0.9 * flip, h - 1.38, z + 0.18), (x + 0.9 * flip, h - 0.36, z + 0.18), (x + 0.05, h - 0.2, z)]
    p = [q[1], (x + 1.7 * flip, h - 1.36, z - 0.02), (x + 1.7 * flip, h - 0.40, z - 0.02), q[2]]
    for a, c in ((q, (0.0, 0.5)), (p, (0.5, 1.0))):
        r = flag
        uv = r.uv(c[0] * r.mw, 0, c[1] * r.mw, r.mh)
        b.picture(a, uv)
        b.picture([a[1], a[0], a[3], a[2]], uv, flip=True)


def bicycle(b, x, z, paint, wheel, along="z"):
    """A child's bicycle: two painted wheels and a frame of four tubes."""
    def P(u, y, d=0.0):
        return (x + d, y, z + u) if along == "z" else (x + u, y, z + d)
    ways = ("e", "w") if along == "z" else ("s", "n")
    for u in (-0.42, 0.42):
        for w, d in zip(ways, (0.012, -0.012)):
            b.disc(w, P(u, 0.30, d), 0.30, "wheel", sides=8, uv=wheel)
    for p, q, w in ((P(-0.42, 0.30), P(0.05, 0.68), 0.045), (P(-0.18, 0.62), P(0.34, 0.70), 0.045), (P(0.42, 0.30), P(0.28, 0.86), 0.045)):
        b.beam(p, q, w, w, b.m[paint])
    b.beam(P(0.28, 0.86, -0.22), P(0.28, 0.86, 0.22), 0.04, 0.04, b.m["iron"])
    b.block(P(-0.22, 0.74), (0.12, 0.05, 0.22) if along == "z" else (0.22, 0.05, 0.12), "iron")


def wheel_face(r, tyre="#26262a", land="#8a8a78"):
    k = r.mw / 2
    r.fill(land)
    for i in range(8):
        a = math.pi * i / 8
        r.fill("#c8c8c0", r.line(k - math.cos(a) * k, k - math.sin(a) * k, k + math.cos(a) * k, k + math.sin(a) * k, 0.018))
    r.fill("#5a5a58", r.oval(k, k, 0.05, 0.05))
    r.fill(tyre, 1 - r.oval(k, k, k * 0.80, k * 0.80))


def stalls(b, x0, x1, z, y, n, way, stall, tile, pic=None):
    """A row of n washroom stalls against the wall at z, opening `way` ("n" or "s")."""
    k = 1 if way == "s" else -1
    w = (x1 - x0) / n
    for i in range(n + 1):
        b.block((x0 + w * i, y + 1.0, z + k * 0.7), (0.05, 1.7, 1.4), stall, solid=True, sides=("s" if k > 0 else "n") + "ewu")
    for i in range(n):
        b.block((x0 + w * (i + 0.5), y + 0.22, z + k * 0.42), (0.38, 0.44, 0.6), tile, sides=("s" if k > 0 else "n") + "ewu")
        b.block((x0 + w * (i + 0.5), y + 0.62, z + k * 0.12), (0.44, 0.42, 0.22), tile, sides=("s" if k > 0 else "n") + "ewu")


# ---------------------------------------------------------------- whole windows, ready for Civic.wall
def outer_window(b, w, h, cols=2, rows=3, frame="#27443a", trim="#d6ccb4", arch=False, blinds=(0.25, 0.0), sides=0.10, sill=0.14, head=0.22, meet=0.5,
                 seed=0.0, glow=0.0, px=None, extra=None, bar=0.045, joints=0.45, name=""):
    """A window as it is seen from the street, in its surround: stone (or timber) at the sides, a sill, a lintel or a ring
    of stones. trim=None: no surround but a thin dark edge. extra(r, x0, y0, x1, y1) paints a last thing on the glass."""
    if arch:
        head = sides
    r = b.piece(w + 2 * sides, h + sill + head, px, name=name or "window %.1f x %.1f" % (w, h))
    x0, y0, x1, y1 = sides, sill, sides + w, sill + h
    t = trim or "#4a4038"
    r.fill(t)
    r.mottle(0.5, 0.4, 0.07)
    if joints and trim:
        for y in np.arange(y0 + joints, y1, joints):
            r.shade(r.box(0, y, r.mw, y + 0.025), op.STAIN, 0.6)
    lights(r, x0, y0, x1, y1, cols, rows, frame, bar, blinds, seed, glow, meet)
    if extra:
        extra(r, x0, y0, x1, y1)
    if arch:
        k, cx, cy = w / 2, (x0 + x1) / 2, y1 - w / 2
        d = np.sqrt((r.X - cx) ** 2 + (r.Y - cy) ** 2)
        up = (r.Y > cy) * 1.0
        r.fill(t, up * (d > k))
        a = np.arctan2(r.Y - cy, r.X - cx)
        n = max(7, int(round(math.pi * k / 0.30))) | 1
        f = (a / math.pi * n) % 1.0
        r.shade(up * (d > k) * ((f < 0.09) | (f > 0.93)), op.STAIN, 0.75)
        r.shade(up * (d <= k) * ramp(d, k - 0.22, k), op.NIGHT, 0.55)
        r.fill(frame, up * (d <= k) * (d > k - 0.05))
    elif trim and head:
        r.fill(mix(t, "#ffffff", 0.12), r.box(0, y1, r.mw, r.mh))
        r.light(r.box(0, r.mh - 0.03, r.mw, r.mh), "#ffffff", 0.3)
        r.shade(r.box(0, y1, r.mw, y1 + 0.03), op.STAIN, 0.6)
    if sill:
        r.fill(mix(t, "#ffffff", 0.18), r.box(0, sill * 0.35, r.mw, sill))
        r.shade(r.box(0, 0, r.mw, sill * 0.35), op.SOOT, 0.75)
        r.light(r.box(0, sill - 0.025, r.mw, sill), "#ffffff", 0.35)
        for x in (0.05, r.mw - 0.07, r.mw * r.rng.uniform(0.3, 0.7)):
            r.drip(x, sill, 0.25, 0.05, op.SOOT, 0.4)
    r.shade((r.noise(0.5, 0.8) ** 2) * (1 - r.box(x0, y0, x1, y1)), op.STAIN, 0.35)
    return Picture(r, w, h, (sides, sill, sides, head), arch=0.0001 if arch else 0.0)


def inner_window(b, w, h, cols=2, rows=3, frame="#e8e0cc", wall="#e4dcc6", arch=False, sides=0.08, sill=0.10, px=None, blinds=(), meet=0.5, land="#7d8a5a", seed=0.0, name=""):
    """The same window from the room."""
    r = b.piece(w + 2 * sides, h + sill + sides, px or b.px * 0.8, name=name or "window %.1f x %.1f from inside" % (w, h))
    r.fill(mix(frame, wall, 0.4))
    r.raised(0, 0, r.mw, r.mh, 0.03)
    daylight(r, sides, sill, sides + w, sill + h, cols, rows, frame, 0.05, land, seed, blinds, meet)
    r.fill(mix(frame, "#ffffff", 0.3), r.box(0, sill * 0.4, r.mw, sill))
    if arch:
        k, cx, cy = w / 2, sides + w / 2, sill + h - w / 2
        d = np.sqrt((r.X - cx) ** 2 + (r.Y - cy) ** 2)
        r.fill(wall, (r.Y > cy) * (d > k + 0.05))
        r.fill(frame, (r.Y > cy) * (d > k - 0.03) * (d <= k + 0.05))
    return Picture(r, w, h, (sides, sill, sides, sides))


# ---------------------------------------------------------------- shops: a whole front as one picture, and what is in its windows
def front_on(b, way, at, a, c, y0, region, tops=None, gaps=()):
    """A wall's whole outdoor face worn by one picture, painted in metres from the wall's left end as it is looked at, and its foot.
    a, c: the wall's ends. tops: [(from, to, height)] for a stepped head. gaps: ways through (middle, width, sill, head)."""
    from oxgate_shapes import pieces_of
    for p, q, top in tops or [(a, c, y0 + region.mh)]:
        for x0, x1, b0, b1 in pieces_of(p, q, y0, top, [(u, w, s, h) for u, w, s, h in (g[:4] for g in gaps)]):
            l, r = (x0 - a, x1 - a) if way in "sw" else (c - x1, c - x0)
            b.show(way, x0, x1, b0, b1, at, region.uv(l, b0 - y0, r, b1 - y0))


def shell(b, along, at, a, c, top, ceil, out, face, gaps=(), cap="trim", inside=True, solid=True, base=0.0, t=0.3, line="lined", roof=0.2, back=None):
    """A flat-roofed shop's wall to its parapet: paint outside, the room's lining to the ceiling, the parapet's back over the
    roof (`roof`: how thick the roof is over the ceiling). face None: the front is worn by `front_on`."""
    gaps = [tuple(g) if len(g) > 4 or g[2] < 0.1 else old.pics(b, tuple(g)) for g in gaps]
    b.wall(along, at, a, c, 0.0, top, out, face, None, gaps=gaps, solid=solid, cap=cap, base=base, t=t)
    if inside:
        b.wall(along, at, a, c, 0.0, ceil, out, None, line, gaps=gaps, solid=False, reveal=None, line_base=0.04, t=t)
    if top > ceil + roof + 0.02:
        way = {("x", 1): "n", ("x", -1): "s", ("z", 1): "w", ("z", -1): "e"}[(along, out)]
        b.rect(way, a, c, ceil + roof, top, at - out * t / 2, back or face, base=0.0)


class Cut:
    """A wall that stands at an angle: from p to q (x, z), left to right as it is looked at from out of doors."""

    def __init__(self, b, p, q, t=0.3):
        self.b, self.p, self.l, self.t = b, p, math.dist(p, q), t
        self.u = ((q[0] - p[0]) / self.l, (q[1] - p[1]) / self.l)
        self.n = (-self.u[1], self.u[0])

    def at(self, s, y, d=0.0):
        """s along it, y up, d out of it (less than 0: in)."""
        return (self.p[0] + self.u[0] * s + self.n[0] * d, y, self.p[1] + self.u[1] * s + self.n[1] * d)

    def quad(self, s0, s1, y0, y1, d=0.0, back=False):
        q = [self.at(s0, y0, d), self.at(s1, y0, d), self.at(s1, y1, d), self.at(s0, y1, d)]
        return [q[1], q[0], q[3], q[2]] if back else q

    def face(self, s0, s1, y0, y1, name, d=0.0, back=False, **k):
        self.b.poly(self.quad(s0, s1, y0, y1, d, back), name, look=(self.n[0] * (-1 if back else 1), 0, self.n[1] * (-1 if back else 1)), **k)

    def show(self, s0, s1, y0, y1, uv, d=0.03, back=False):
        self.b.picture(self.quad(s0, s1, y0, y1, d, back), uv)

    def window(self, s, w, y0, y1, pair):
        """A window in it, painted on both faces."""
        for pic, d, back in ((pair[0], 0.03, False), (pair[1], -self.t - 0.03, True)):
            if pic is not None:
                kx, ky, m = w / pic.w, (y1 - y0) / pic.h, pic.margin
                self.show(s - w / 2 - m[0] * kx, s + w / 2 + m[2] * kx, y0 - m[1] * ky, y1 + m[3] * ky, pic, d, back)

    def hit(self, s0, s1, y0, y1):
        self.b.slab([self.at(s, 0, d)[::2] for s, d in ((s0, 0), (s1, 0), (s1, -self.t), (s0, -self.t))], y0, y1, self.b.first, solid=True, seen=False)

    def doorway(self, s0, s1, top, frame, reveal="reveal", wide=0.12):
        """The way through: its sides, its head and a flat casing outside."""
        b, t = self.b, self.t
        for s, k in ((s0, 1), (s1, -1)):
            b.poly([self.at(s, 0.04, 0), self.at(s, 0.04, -t), self.at(s, top, -t), self.at(s, top, 0)], reveal, look=(self.u[0] * k, 0, self.u[1] * k))
        b.poly([self.at(s0, top, 0), self.at(s1, top, 0), self.at(s1, top, -t), self.at(s0, top, -t)], reveal, look=(0, -1, 0))
        for a, c, y0, y1 in ((s0 - wide, s0, 0.0, top + wide), (s1, s1 + wide, 0.0, top + wide), (s0, s1, top, top + wide)):
            self.face(a, c, y0, y1, frame, 0.02)


def strips(b, wide, table):
    """Paints that go round for ever: {role: (height in metres, pixels a metre, painting function[, role, anchor])}. wide: how
    far the sheet's width goes at 30 pixels a metre is wide = sheet.w / px, so each strip's own px sets its width."""
    for name, (mh, px, how, *more) in table.items():
        r = b.piece(wide, mh, px, wrap=True)
        how(r)
        b.paint(name, r, "strip", role=more[0] if more else "painted", anchor=more[1] if len(more) > 1 else "foot")


def upright(r, colour=None, board=0.28, batten=0.05, worn=0.4):
    """Upright boards with a batten over each joint: a barn's walls. "wall": near neutral, for the game to tint."""
    near = colour == "wall"
    base = np.array(op.rgb(op.NEUTRAL if near else colour or "#8f342a"), np.float32)
    r.px[:] = base
    n = max(1, round(r.mw / board))
    w = r.mw / n
    k = np.array([r.rng.uniform(-0.07, 0.06) for _ in range(n + 1)], np.float32)
    r.px *= 1 + k[np.minimum((r.X / w).astype(int), n)][..., None]
    r.mottle(0.12, 2.0, 0.10)
    d = np.abs((r.X / w + 0.5) % 1.0 - 0.5) * w
    on = np.broadcast_to(d < batten / 2, (r.ny, r.nx)) * 1.0
    r.light(on, "#ffffff", 0.16)
    side = np.broadcast_to((((r.X / w + 0.5) % 1.0 - 0.5) * w > batten / 2) & (((r.X / w + 0.5) % 1.0 - 0.5) * w < batten / 2 + 0.035), (r.ny, r.nx)) * 1.0
    r.shade(side, op.SOOT if near else op.NIGHT, 0.6)
    if worn:
        r.fill("#a3937c" if near else "#a08a74", ramp(r.noise(0.10, 0.9, 2), 0.74 - 0.10 * worn, 0.95 - 0.10 * worn), 0.5)


def leaves(r, soil=0.0, tones=("#3f6a34", "#55843a", "#6f9a45", "#2f5530"), blooms=(), size=0.07, n=None):
    """Foliage filling a piece, dark low and light at the top; blooms: colours dotted through it."""
    r.fill(tones[3])
    n = n or int(r.mw * r.mh / (size * size) * 1.1)
    order = sorted(((r.rng.uniform(0, r.mw), r.rng.uniform(soil, r.mh)) for _ in range(n)), key=lambda q: -q[1])
    for i, (x, y) in enumerate(order):
        up = (y - soil) / max(r.mh - soil, 1e-6)
        c = tones[int(np.clip(up * 3 + r.rng.uniform(-0.9, 0.9), 0, 2.99))] if up > 0.15 else tones[3]
        r.fill(c, r.oval(x, y, size * r.rng.uniform(0.5, 1.0), size * r.rng.uniform(0.35, 0.8)))
    for _ in range(int(n * 0.16) if blooms else 0):
        x, y = r.rng.uniform(0, r.mw), r.rng.uniform(soil + 0.25 * (r.mh - soil), r.mh)
        r.fill(blooms[int(r.rng.integers(len(blooms)))], r.oval(x, y, size * 0.5, size * 0.45))
    if soil:
        r.fill("#3a2a1e", r.box(0, 0, r.mw, soil))


def runs(r, n, top, long=(0.4, 1.6), colour=op.SOOT, alpha=0.3):
    """Rain's marks below a line."""
    for _ in range(n):
        r.drip(r.rng.uniform(0, r.mw), top, r.rng.uniform(*long), r.rng.uniform(0.05, 0.14), colour, alpha * r.rng.uniform(0.7, 1.4))


def float_ring(b, c, r, way, pic, rim, deep=0.18, sides=8):
    """An inflated ring: a short fat drum, the hole painted on both its faces."""
    k = {"s": 2, "n": 2, "e": 0, "w": 0, "u": 1, "d": 1}[way]
    for w, d in ((way, deep / 2), ({"s": "n", "e": "w", "u": "d"}[way], -deep / 2)):
        if w == "d":
            continue
        q = list(c)
        q[k] += d
        b.disc(w, q, r, None, sides, uv=pic)
    P = []
    for i in range(sides):
        a = math.tau * (i + 0.5) / sides
        u, v = r * math.cos(a), r * math.sin(a)
        P.append((u, v))
    for (u0, v0), (u1, v1) in zip(P, P[1:] + P[:1]):
        place = lambda u, v, d: {0: (c[0] + d, c[1] + v, c[2] + u), 1: (c[0] + u, c[1] + d, c[2] + v), 2: (c[0] + u, c[1] + v, c[2] + d)}[k]
        mid = place((u0 + u1) / 2, (v0 + v1) / 2, 0)
        b.poly([place(u0, v0, -deep / 2), place(u1, v1, -deep / 2), place(u1, v1, deep / 2), place(u0, v0, deep / 2)], rim, look=[p - q for p, q in zip(mid, c)])


def ring_face(r, colour, stripe="#efe8d6"):
    d = np.sqrt((r.X - r.mw / 2) ** 2 + (r.Y - r.mh / 2) ** 2) / (r.mw / 2)
    r.fill(colour)
    a = np.arctan2(r.Y - r.mh / 2, r.X - r.mw / 2)
    r.fill(stripe, ((a / math.pi * 3) % 1.0 < 0.22) * 1.0)
    r.shade(np.abs(d - 0.72) * 2.4, op.NIGHT, 0.5)
    r.light(np.clip(1 - np.abs(d - 0.70) * 8, 0, 1) * (r.Y > r.mh / 2), "#ffffff", 0.5)
    r.fill("#26241f", (d < 0.45) * 1.0)


def loaf_row(r, x0, x1, y, n, h, tones=("#b9762f", "#8c5424", "#cf9548"), chance=0.12):
    w = (x1 - x0) / n
    for i in range(n):
        if r.rng.random() < chance:
            continue
        x, c = x0 + w * (i + 0.5), tones[int(r.rng.integers(len(tones)))]
        k = r.rng.uniform(0.85, 1.05)
        r.fill(mix(c, "#000000", 0.35), r.oval(x, y + h * 0.42, w * 0.47, h * 0.52 * k) * (r.Y > y))
        r.fill(c, r.oval(x, y + h * 0.50, w * 0.42, h * 0.44 * k) * (r.Y > y))
        r.light(r.oval(x - w * 0.08, y + h * 0.66, w * 0.24, h * 0.16), "#ffe6b0", 0.45)


def tin_row(r, x0, x1, y, n, h, tones=("#c8a03a", "#3e6c97", "#b0463a", "#6d9a4c", "#e9e2cf", "#7a4f7a"), chance=0.08):
    w = (x1 - x0) / n
    c = tones[0]
    for i in range(n):
        if r.rng.random() < 0.4 or i == 0:
            c, k, tag = tones[int(r.rng.integers(len(tones)))], r.rng.uniform(0.6, 1.0), r.rng.random() < 0.7
        if r.rng.random() < chance:
            continue
        a, d = x0 + w * i + w * 0.06, x0 + w * (i + 1) - w * 0.06
        r.fill(c, r.box(a, y, d, y + h * k))
        if tag:
            r.fill("#efe6d0", r.box(a, y + h * k * 0.3, d, y + h * k * 0.62), 0.85)
        r.light(r.box(a + w * 0.12, y, a + w * 0.3, y + h * k), "#ffffff", 0.3)
        r.shade(r.box(d - w * 0.16, y, d, y + h * k), op.NIGHT, 0.45)


def shelves(r, x0, y0, x1, y1, rows, goods, back="#5a4430", wood="#8a6440"):
    """Shelves with something on each: goods(r, x0, x1, y, room above it, row)."""
    r.fill(back, r.box(x0, y0, x1, y1))
    h = (y1 - y0) / rows
    for k in range(rows):
        y = y0 + h * k
        r.shade(r.box(x0, y + h * 0.72, x1, y + h), op.NIGHT, 0.6)
        r.fill(wood, r.box(x0, y, x1, y + 0.05))
        r.light(r.box(x0, y + 0.035, x1, y + 0.05), "#ffe6b0", 0.4)
        goods(r, x0 + 0.05, x1 - 0.05, y + 0.05, h * 0.74, k)
    for x in (x0, x1 - 0.05):
        r.fill(wood, r.box(x, y0, x + 0.05, y1))


def show_window(r, x0, y0, x1, y1, inside, frame="#35564a", cols=2, transom=0.0, warm="#8a6238", dark="#43342a", floor="#5d4630", bar=0.06, gleam=0.34, blind=0.0, seed=0.0):
    """A shop's glass seen from the street: a warm room, dimmer to the back, and `inside(r, x0, y0, x1, y1)`'s goods in front
    of it, the sky thrown back at the top, two slanting gleams, frame and bars. transom: height of a row of small lights."""
    op.glows(r, x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05)
    m = r.box(x0, y0, x1, y1)
    h = y1 - y0
    r.fill(dark, m)
    r.fill(warm, m * r.oval((x0 + x1) / 2, y0 + h * 0.62, (x1 - x0) * 0.60, h * 0.52, 0.9), 0.75)
    r.fill(floor, r.box(x0, y0, x1, y0 + h * 0.20), 0.8)
    inside(r, x0, y0, x1, y1)
    r.shade(m * ramp(r.Y, y1 - h * 0.35, y1), "#1c1712", 0.55)
    r.fill("#8fb0b8", m * ramp(r.Y, y0 + h * 0.45, y1 + h * 0.2), 0.42)
    s = (r.X - x0) + (r.Y - y0) * 0.55
    w = x1 - x0
    for f, k in ((0.18, 0.10), (0.27, 0.035), (0.70, 0.13)):
        f = (f + seed * 0.37) % 0.9
        r.light(m * (ramp(s, w * f, w * f + 0.05) - ramp(s, w * f + w * k, w * f + w * k + 0.05)), "#e8f2f0", gleam)
    if blind:
        r.fill("#d9c08e", r.box(x0, y1 - h * blind, x1, y1))
        r.shade(r.box(x0, y1 - h * blind, x1, y1 - h * blind + 0.04), op.STAIN, 0.8)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.0, 0.28)), op.NIGHT, 0.6)
    r.shade(m * (1 - ramp(np.minimum(r.X - x0, x1 - r.X), 0.0, 0.10)), op.NIGHT, 0.4)
    lit = mix(frame, "#ffffff", 0.35)
    xs = [x0 + (x1 - x0) * i / cols for i in range(cols + 1)]
    for i, x in enumerate(xs):
        x = min(max(x, x0 + bar / 2), x1 - bar / 2)
        r.fill(frame, r.box(x - bar / 2, y0, x + bar / 2, y1))
        r.fill(lit, r.box(x - bar / 2, y0, x - bar / 2 + 0.018, y1), 0.7)
    rows = [y0 + bar / 2, y1 - bar / 2] + ([y1 - transom] if transom else [])
    for y in rows:
        r.fill(frame, r.box(x0, y - bar / 2, x1, y + bar / 2))
        r.fill(lit, r.box(x0, y + bar / 2 - 0.018, x1, y + bar / 2), 0.7)
    if transom:
        for x in np.arange(x0 + 0.42, x1 - 0.1, 0.42):
            r.fill(frame, r.box(x - 0.015, y1 - transom, x + 0.015, y1))


def lamp_in(r, x, y, top, c="#ffe2a0", shade_="#6d8a7c", w=0.2):
    """A lamp hanging in a painted room, lit."""
    r.fill("#2a241e", r.line(x, y, x, top, 0.02))
    r.light(r.oval(x, y - 0.25, 0.8, 0.6, 0.95), c, 0.35)
    r.fill(shade_, r.poly([(x - w, y - 0.02), (x + w, y - 0.02), (x + w * 0.35, y + 0.18), (x - w * 0.35, y + 0.18)]))
    r.fill(c, r.oval(x, y - 0.03, w * 0.6, 0.05))


def shop_window(b, w, h, inside, frame="#35564a", cols=2, sides=0.08, sill=0.12, head=0.08, trim=None, px=None, name="", **k):
    """`show_window` as a picture with its frame, to lay in a wall that repeats."""
    r = b.piece(w + 2 * sides, h + sill + head, px, name=name)
    r.fill(trim or frame)
    r.mottle(0.6, 0.5, 0.07)
    show_window(r, sides, sill, sides + w, sill + h, inside, frame, cols, **k)
    r.fill(mix(trim or frame, "#ffffff", 0.2), r.box(0, sill * 0.35, r.mw, sill))
    r.light(r.box(0, sill - 0.025, r.mw, sill), "#ffffff", 0.35)
    r.shade(r.box(0, 0, r.mw, sill * 0.35), op.SOOT, 0.7)
    return Picture(r, w, h, (sides, sill, sides, head))


def shoe_row(r, x0, x1, y, h, tones=("#6b3f24", "#26221f", "#8c2f26", "#a87a45", "#3f4a5a")):
    """Boots and shoes side by side on a shelf, for `shelves`."""
    for i, x in enumerate(np.arange(x0 + 0.04, x1 - 0.26, 0.31)):
        c = tones[int(r.rng.integers(len(tones)))]
        r.fill(c, r.box(x, y, x + 0.12, y + min(h * 0.75, 0.30 if i % 3 else 0.17)))
        r.fill(c, r.oval(x + 0.15, y + 0.05, 0.11, 0.06))
        r.fill("#1c1512", r.box(x, y, x + 0.26, y + 0.02))


def fruit_row(r, x0, x1, y0, h, seed=0):
    """Greengrocer's boxes along a sill, tilted to the street: each heaped with one thing."""
    tones = ("#b5402c", "#d98a2e", "#7f9f45", "#d8b93a", "#6b3a5a", "#5f8a3a", "#c9703a")
    n = max(1, round((x1 - x0) / 0.62))
    w = (x1 - x0) / n
    for i in range(n):
        a, c = x0 + w * i + 0.02, x0 + w * (i + 1) - 0.02
        tone = tones[(i * 3 + seed) % len(tones)]
        r.fill(mix(tone, "#1c1410", 0.55), r.box(a, y0, c, y0 + h))
        for j in range(3):
            for u in np.arange(a + 0.06 + 0.04 * (j % 2), c - 0.03, 0.095):
                y = y0 + h * (0.42 + 0.24 * j)
                r.fill(mix(tone, "#ffffff" if j == 2 else "#000000", 0.12), r.oval(u, y, 0.05, 0.05))
                r.light(r.oval(u - 0.015, y + 0.02, 0.018, 0.018), "#ffffff", 0.4)
        r.fill("#a8804e", r.box(a, y0, c, y0 + h * 0.34))
        r.shade(r.box(a, y0, c, y0 + h * 0.05), op.NIGHT, 0.6)
        r.fill("#efe8d6", r.box((a + c) / 2 - 0.08, y0 + h * 0.10, (a + c) / 2 + 0.08, y0 + h * 0.50))      # the price


def striped(r, a="#a03a2c", b="#e6d8b8", every=0.6, fold=0.0):
    """Awning canvas, faded: stripes down the slope."""
    n = max(1, round(r.mw / every))
    r.fill(b)
    r.fill(a, ((r.X * n / r.mw) % 1.0) < 0.5)
    r.mottle(0.7, 0.5, 0.10)
    r.shade(r.noise(1.2, 0.8) ** 2, op.STAIN, 0.35)
    r.shade(1 - ramp(r.Y, 0, 0.10), op.STAIN, 0.4)


def crate(r, colour="#c9c0a4", rows=3, line=op.STAIN):
    """Sacks or trays, stacked: the side of a pile."""
    r.fill(colour)
    h = r.mh / rows
    for k in range(rows):
        r.shade(r.box(0, k * h, r.mw, k * h + 0.05), line, 0.8)
        r.light(r.box(0, k * h + h - 0.05, r.mw, k * h + h), "#ffffff", 0.25)
        r.shade(r.box(r.rng.uniform(0, r.mw * 0.5), k * h, r.mw, k * h + h), line, 0.10)
    r.mottle(0.3, 0.2, 0.08)


def rack_of(r, goods, rows=4, steel="#b4b9ba", dark="#2e2c2a"):
    """An open rack on wheels: posts, trays, and goods(r, x0, x1, y, h, k) on each."""
    r.fill(dark)
    h = (r.mh - 0.15) / rows
    for k in range(rows):
        y = 0.15 + h * k
        r.fill(steel, r.box(0, y, r.mw, y + 0.035))
        goods(r, 0.05, r.mw - 0.05, y + 0.035, h * 0.6, k)
    for x in (0, r.mw - 0.045):
        r.fill(steel, r.box(x, 0.05, x + 0.045, r.mh))


def stained(r, x0, y0, x1, y1, cols, rows, tones=("#e0a43a", "#d98a2e", "#e8c060", "#c9702c", "#efd58a"), odd="#5f8f8a", within=1.0, lead="#2a2420"):
    """Coloured glass in lead: small panes of `tones`, and here and there an `odd` one. within: a mask to keep to."""
    w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            a, c = x0 + w * i, y0 + h * j
            r.fill(odd if r.rng.random() < 0.08 else tones[int(r.rng.integers(len(tones)))], r.box(a, c, a + w, c + h) * within)
            r.light(r.poly([(a, c), (a + w * 0.4, c), (a + w, c + h), (a + w * 0.6, c + h)]) * within, "#fff6d8", r.rng.uniform(0.0, 0.35))
    for i in range(cols + 1):
        r.fill(lead, r.box(x0 + w * i - 0.012, y0, x0 + w * i + 0.012, y1) * within)
    for j in range(rows + 1):
        r.fill(lead, r.box(x0, y0 + h * j - 0.012, x1, y0 + h * j + 0.012) * within)


def drawers(r, colour="#8d9490", cols=5, rows=4, handle="#d5d8d4"):
    """Filing cabinets, side by side."""
    w, h = r.mw / cols, r.mh / rows
    r.fill(colour)
    for i in range(cols):
        r.fill(mix(colour, ("#3b4f63", "#ffffff", "#000000")[i % 3], 0.12), r.box(i * w, 0, i * w + w, r.mh))
        for k in range(rows):
            r.raised(i * w + 0.02, k * h + 0.02, i * w + w - 0.02, k * h + h - 0.02, 0.02)
            r.fill(handle, r.box(i * w + w * 0.35, k * h + h * 0.62, i * w + w * 0.65, k * h + h * 0.70))
            r.fill("#efe8d6", r.box(i * w + w * 0.38, k * h + h * 0.40, i * w + w * 0.62, k * h + h * 0.55))
    r.mottle(0.5, 0.4, 0.06)


# ---------------------------------------------------------------- the older scripts' calls, painted
def _n(mat):
    return mat if isinstance(mat, str) or mat is None else mat.name


def glazed(r, warm=0.0):
    op.pane(r, 0.0, 0.0, r.mw, r.mh, 0.0, warm=warm)


class old:
    """The calls the unpainted schools, halls and shops were built with (wall, door, sheet, pad ...), giving painted faces, so
    a script keeps its plan and its solid shape. Set on the Civic first:
      b.windows   {name or (width, height): (Picture outside, Picture inside)}: a glazed gap takes the one nearest its size
      b.doors     {"door": Region, ...}: a leaf's picture by its role; anything unknown takes "door"
      b.levels    the floors' heights, where the inside wall's paint starts anew
      b.desks     a Desks; b.casing_role, b.string: paints for door casings and for the sides of stairs"""

    @staticmethod
    def pics(b, gap):
        if len(gap) > 4:
            return gap
        w, h = gap[1], gap[3] - gap[2]
        best = min(b.windows, key=lambda k: abs(math.log(k[0] / w)) + abs(math.log(k[1] / h)))
        off = max(abs(math.log(best[0] / w)), abs(math.log(best[1] / h)))
        if off > 0.42:
            print("OC_BUILD   window %.2f x %.2f wears one made for %.2f x %.2f" % (w, h, *best))
        out, in_ = b.windows[best]
        return tuple(gap) + (out, in_)

    @staticmethod
    def wall(b, along, at, a, c, top, mat, gaps=(), bottom=0.0, t=0.3, line=None, out=1, solid=True, seen=True, glazed=(), base=0.0, skip_out=(), line_top=None):
        """line_top: where the inner face stops, at the ceiling, when a parapet carries the outer one up past a flat roof."""
        gaps = [old.pics(b, tuple(g)) if g in glazed else tuple(g) for g in gaps]
        mat, line = _n(mat), _n(line)
        slope = isinstance(top, (list, tuple))
        low = min(y for _, y in top) if slope else top
        if low <= bottom + 0.01:
            low = bottom
        high = [g for g in gaps if g[3] > low - 0.05 and slope]
        flat = [g for g in gaps if g not in high]
        levels = [v for v in getattr(b, "levels", [0.04])]
        lined_ = line == "lined"
        way = next((g for g in high if len(g) == 4), None)
        if way:                                                             # a door under a slope: the wall either side of it, and over it
            from oxgate_shapes import level
            u0, u1 = way[0] - way[1] / 2, way[0] + way[1] / 2
            rest = [g for g in gaps if g is not way]
            for p, q, y in ((a, u0, bottom), (u0, u1, way[3]), (u1, c, bottom)):
                if q - p > 0.01:
                    part = [(p, level(top, p))] + [v for v in top if p + 1e-6 < v[0] < q - 1e-6] + [(q, level(top, q))]
                    here = [g for g in rest if p <= g[0] <= q]
                    old.wall(b, along, at, p, q, part, mat, here, y, t, line, out, solid, seen, [g for g in here if len(g) > 4], base, skip_out)
            b.wall(along, at, u0, u1, bottom, way[3], out, None, None, gaps=[way], t=t, solid=False)
            return

        def bands(y0, y1):
            if not lined_:
                return [(y0, y1, y0)]
            cuts = [v for v in levels if y0 + 0.05 < v < y1 - 0.3]
            ys = [y0] + cuts + [y1]
            return [(p, q, max([v for v in levels if v <= p + 0.05] or [p])) for p, q in zip(ys, ys[1:])]
        if low > bottom:
            b.wall(along, at, a, c, bottom, low, out, mat, gaps=flat, t=t, solid=solid, base=base, skip_out=skip_out)
            if line:
                for y0, y1, foot in bands(bottom, min(low, line_top or low)):
                    b.wall(along, at, a, c, y0, y1, out, None, line, gaps=flat, t=t, solid=False, reveal=None, line_base=foot)
        if slope:
            P = [q for q in top if a - 1e-6 <= q[0] <= c + 1e-6]
            turn = [(q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]) for p, q, r in zip(P, P[1:], P[2:])]
            parts = [P] if all(v <= 1e-6 for v in turn) else [[p, q] for p, q in zip(P, P[1:])]
            for q in parts:
                ring = [(q[0][0], low), (q[-1][0], low)] + [p for p in q[::-1] if p[1] > low + 1e-4]
                if len(ring) >= 3 and q[-1][0] - q[0][0] > 0.01:
                    b.gable_end(along, at, ring, out, mat, None if not line else "plaster" if lined_ else line, t=t, solid=solid, base=base)
        front, back = (("s", "n") if along == "x" else ("e", "w"))[::1 if out > 0 else -1]
        for g in high:
            for side, k, s in ((front, 4, out), (back, 5, -out)):
                pic = g[k] if len(g) > k else None
                if pic is None or (k == 5 and not line):
                    continue
                kx, ky = g[1] / pic.w, (g[3] - g[2]) / pic.h
                b.show(side, g[0] - g[1] / 2 - pic.margin[0] * kx, g[0] + g[1] / 2 + pic.margin[2] * kx, g[2] - pic.margin[1] * ky, g[3] + pic.margin[3] * ky, at + s * (t / 2 + 0.03), pic)

    @staticmethod
    def window(b, *a, **k):
        """Nothing: the wall wears it."""

    @staticmethod
    def door(b, along, at, out, gap, m, leaves=1, leaf="door", frame=None, shut=False, light=True, t=0.3, inwards=True, hinge=1, swing=90.0):
        u, w, s, h = gap[:4]
        pic = b.doors.get(leaf) or b.doors["door"]
        role = getattr(b, "casing_role", "frame")
        b.casing(along, at, gap, out, role, t=t)
        if shut:
            front, back = (("s", "n") if along == "x" else ("e", "w"))[::1 if out > 0 else -1]
            for side, d in ((front, 0.05), (back, -0.05)):
                for i in range(leaves):
                    b.show(side, u - w / 2 + w * i / leaves, u - w / 2 + w * (i + 1) / leaves, s, h, at + out * d, pic)
            b.hit((u, (s + h) / 2, at) if along == "x" else (at, (s + h) / 2, u), (w, h - s, 0.2) if along == "x" else (0.2, h - s, w))
        else:
            b.leaf(along, at, gap, out, pic, role, leaves=leaves, inwards=inwards, hinge=hinge, t=t, swing=swing)

    @staticmethod
    def loft(b, ra, rb, mat, solid=False, seen=True, a_mat=None, b_mat=None):
        from oxgate_shapes import loft
        loft(b, ra, rb, mat, solid=solid, seen=seen, a_mat=a_mat, b_mat=b_mat)

    @staticmethod
    def sheet(b, pts, thick, mat, under=None, solid=True, seen=True, edge=None, edges=None):
        b.slope(pts, _n(mat), under=_n(under) or _n(mat), edge=_n(edge) or getattr(b, "edge_role", None) or _n(mat), thick=thick, solid=solid, edges=edges)

    @staticmethod
    def pad(b, x0, x1, z0, z1, mat, top=0.04, deep=0.04):
        b.pad(x0, x1, z0, z1, _n(mat), top=top)

    @staticmethod
    def footing(b, x0, x1, z0, z1, mat, up=0.0, down=1.6, out=0.06):
        b.skirt(x0, x1, z0, z1, _n(mat), up=up, down=down, out=out)

    @staticmethod
    def floor(b, rect, y, mat, holes=(), thick=0.25, under=None, solid=True):
        b.floor(*rect, y, _n(mat), holes, thick=thick, under=_n(under), solid=solid, edge=getattr(b, "string", None) if holes else None)

    @staticmethod
    def stair(b, along, u0, u1, c0, c1, y0, y1, mat, soffit=0.22, filled=False):
        b.stair(along, u0, u1, c0, c1, y0, y1, _n(mat), getattr(b, "string", None) or _n(mat), under=_n(mat), filled=filled)

    @staticmethod
    def rail(b, p, q, mat, h=1.0, every=1.6, solid=True, bars=1):
        b.rail(p, q, _n(mat), h=h, every=max(every, 1.6), solid=solid, bars=bars)

    @staticmethod
    def table(b, x, z, sx, sz, m, top="wood", leg="iron", h=0.75, solid=True, y=0.0):
        """A table: a body whose sides are painted with legs, and its top."""
        b.table_at(x, y, z, sx, sz, h, solid)

    @staticmethod
    def seat(b, x, y, z, way, *a, **k):
        b.desks.chair(x, y, z, way)

    @staticmethod
    def glazing(b, along, at, out, a, c, pics, inner, top, y=0.0, solid=True, t=0.12):
        """A wall of window bays side by side: pics, one picture of a bay from outside each; inner, one or more from the room."""
        n = len(pics)
        w = (c - a) / n
        front, back = (("s", "n") if along == "x" else ("e", "w"))[::1 if out > 0 else -1]
        inner = inner if isinstance(inner, (list, tuple)) else [inner]
        for i, p in enumerate(pics):
            b.show(front, a + w * i, a + w * (i + 1), y, top, at + out * t / 2, p)
            b.show(back, a + w * i, a + w * (i + 1), y, top, at - out * t / 2, inner[i % len(inner)])
        c_, s_ = (((a + c) / 2, (y + top) / 2, at), (c - a, top - y, t)) if along == "x" else ((at, (y + top) / 2, (a + c) / 2), (t, top - y, c - a))
        if solid:
            b.hit(c_, s_)

    @staticmethod
    def lockers(b, x0, k, z, way, pic, y=0.04, w=0.42, deep=0.38, top="iron"):
        """A run of k lockers whose backs are at z, looking `way` ("n" or "s"): one box, its front a picture."""
        zc = z + (deep / 2 if way == "s" else -deep / 2)
        b.block((x0 + w * k / 2, y + 0.88, zc), (w * k, 1.76, deep), top, pics={way: pic.uv(0, 0, min(pic.mw, w * k), pic.mh)}, sides=way + "ewu", solid=True)


def bay(r, panel, frame="#e6e6dc", sill=0.9, head=None, lights_=2, blinds=(0.2, 0.0), seed=0.0, extra=None, glow=0.0, post=0.10):
    """One bay of a 1950s window wall: an enamel panel, glass, a band over, a post each side."""
    head = head or r.mh - 0.30
    r.fill(frame)
    if panel:
        r.fill(panel, r.box(post, 0.06, r.mw - post, sill - 0.05))
        r.mottle(0.7, 0.4, 0.05)
        r.light(r.box(post, sill - 0.11, r.mw - post, sill - 0.05), "#ffffff", 0.3)
        r.shade(r.box(post, 0.06, r.mw - post, 0.30), op.SOOT, 0.45)
        for _ in range(4):
            r.drip(r.rng.uniform(post, r.mw - post), sill, r.rng.uniform(0.3, 0.7), 0.05, op.RUST, 0.3)
    lights(r, post * 0.8, sill if panel else 0.05, r.mw - post * 0.8, head, lights_, 1 if not panel else 2, frame, 0.05, blinds, seed, glow)
    if extra:
        extra(r, post, sill, r.mw - post, head)
    for x in (0.0, r.mw - post * 0.8):
        r.fill(frame, r.box(x, 0, x + post * 0.8, r.mh))
        r.shade(r.box(x, 0, x + 0.02, r.mh), op.STAIN, 0.6)
    r.fill(frame, r.box(0, head, r.mw, r.mh))
    r.shade(r.box(0, head, r.mw, head + 0.03), op.STAIN, 0.6)
    r.shade(r.box(0, r.mh - 0.10, r.mw, r.mh), op.NIGHT, 0.45)                    # under the eaves


def bay_inside(r, frame="#ece9dc", panel="#d8d3c0", sill=0.9, head=None, cols=2, seed=0.0, things=True):
    head = head or r.mh - 0.30
    r.fill(frame)
    if sill > 0.2:
        r.fill(panel, r.box(0, 0.12, r.mw, sill - 0.04))
        r.mottle(0.8, 0.5, 0.05)
    r.fill("#5a5046", r.box(0, 0, r.mw, 0.12))
    daylight(r, 0.05, sill, r.mw - 0.05, head, cols, 1, frame, 0.05, seed=seed)
    if things and sill > 0.2:                                                   # what stands on the sill: a jar, books, a plant
        for x, c, w, h in ((0.35, "#4d7a50", 0.16, 0.30), (0.62, "#b5532f", 0.12, 0.16), (1.55, "#d3a236", 0.22, 0.14), (1.80, "#4f6f9c", 0.10, 0.24)):
            if x + w < r.mw - 0.1:
                r.fill(c, r.box(x, sill + 0.02, x + w, sill + h), 0.95)
    r.shade(r.box(0, r.mh - 0.08, r.mw, r.mh), op.STAIN, 0.4)


def locker_fronts(r, colour, n, dented=True):
    w = r.mw / n
    r.fill(colour)
    r.mottle(0.5, 0.9, 0.06)
    for i in range(n):
        x = i * w
        r.fill(mix(colour, "#ffffff", r.rng.uniform(-0.0, 0.10)), r.box(x, 0, x + w, r.mh), 0.6)
        r.shade(r.box(x, 0, x + 0.03, r.mh), op.NIGHT, 0.75)
        r.light(r.box(x + 0.03, 0.1, x + 0.05, r.mh), "#ffffff", 0.3)
        for k in range(4):
            r.shade(r.box(x + 0.12, r.mh - 0.20 - 0.07 * k, x + w - 0.09, r.mh - 0.17 - 0.07 * k), op.NIGHT, 0.7)
        r.fill("#c8c8c0", r.box(x + w - 0.09, r.mh * 0.52, x + w - 0.06, r.mh * 0.60))
        if r.rng.random() < 0.25:
            c = ("#efe8d6", "#d8a23c", "#b23a33")[int(r.rng.integers(3))]
            r.fill(c, r.box(x + 0.12, r.mh * 0.62, x + 0.26, r.mh * 0.74))
    r.shade(r.box(0, 0, r.mw, 0.12), op.NIGHT, 0.7)
    r.light(r.box(0, r.mh - 0.03, r.mw, r.mh), "#ffffff", 0.35)
