"""The painted Flatiron: today's `kit_flatiron` (25.0 x 30.0 m wedge, cornice 12.50 m, crest 14.17 m), the tavern at the point
of Market Road, drawn the painted way.

    kit_flatiron_painted          the shop windows painted, like everything over them
    kit_flatiron_painted_glass    ten of the twelve shop windows real glass, so the bar can be seen from the street. The two
                                  behind the bar stay painted in both: the back bar stands against them

OC_GLASS=0 builds only the painted one, OC_GLASS=1 only the glass one. The glass is one object, `glass`, of one material,
`glass_clear`, on the picture every shop on Main shares (art/data/kit_shopfront_pane.png), with an empty at each pane
(pane_*), as art/lib/oc_painter_main.py makes them. Its sign bands are blank: names are somebody else's job.

Same doors, floor, columns, bar and solid shape as today's model, which is not changed. The two long solid islands are drawn
as high-backed benches. Upstairs nobody can go: it is paint, an accountant's below and lodgers above.

Run with:  python3 art/build.py kit_flatiron_painted
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
import numpy as np

import oc_house as oh
import oc_painter as op
from oc_house import Wall
from oc_painter import NIGHT, SOOT, STAIN, Sheet, Skin, mix, ramp

NAME = "kit_flatiron_painted"
KINDS = {"0": (False,), "1": (True,)}.get(os.environ.get("OC_GLASS", ""), (False, True))
W, E, N, S, PE = -12.5, 12.5, -15.0, 15.0, -8.90
PX, T, FL, CEIL, F2, F3, ROOF, TOP = (W + PE) / 2, 0.34, 0.08, 4.02, 4.30, 7.80, 11.42, 12.50
LONG = math.hypot(E - PE, N - S)
TX, TZ = (E - PE) / LONG, (N - S) / LONG
NX, NZ = -TZ, TX
BRICK, LIME, TRIM, DOOR = "#ad6a4a", "#d8d0be", "#27404a", "#6b2c24"
GLASS_LOW, GLASS_HIGH = 0.80, 3.00

# the shop windows: (middle, width, what is behind it, real glass in the glass one)
WEST = ((12.30, 3.88, "mug", True), (7.80, 4.08, "curtain", True), (3.20, 4.08, "bottles", False), (-1.40, 4.08, "bottles", False),
        (-6.00, 4.08, "curtain", True), (-9.79, 2.46, "plant", True))
DIAG = ((3.30, 4.40, "mug", True), (8.24, 4.40, "curtain", True), (13.18, 4.40, "plant", True), (18.12, 4.40, "curtain", True), (23.06, 4.40, "mug", True),
        (28.00, 4.40, "curtain", True))
WEST_CUT, DIAG_CUT = 0.90, 20.59
# upstairs, floor two then three: what hangs and what is on the sill
UP_WEST = ((("blind:0.5", ()), ("blind:0.5", ("plant",)), ("blind:0.3", ()), ("blind:0.5", ("lamp",)), ("blind:0.8", ()), ("blind:0.5", ()), ("none", ("boxes",)), ("none", ("boxes",))),
           (("lace", ("plant",)), ("lace", ()), ("sheet:tartan", ("bottles",)), ("sheet:tartan", ()), ("roller:0.4", ("cat",)), ("drape", ("lamp",)), ("drape", ()), ("foil", ())))
UP_DIAG = ((("blind:0.5", ()), ("blind:0.7", ()), ("blind:0.5", ("trophies",)), ("blind:0.4", ()), ("none", ("plant",)), ("none", ()), ("drape", ()), ("drape", ("cooler",)), ("blind:1.0", ()), ("ply", ())),
           (("drape", ("guitar",)), ("sheet:stars", ("stars",)), ("sheet:stripes", ()), ("roller:0.5", ("cooler",)), ("lace", ("candle",)), ("lace", ("cat",)), ("sheet:ducks", ("drawings",)), ("none", ("tv",)),
            ("drape", ("plant",)), ("roller:0.7", ())))
CLOTH = ("#efe6d0", "#c9853f", "#7d5f86", "#d8c08a", "#a8483a", "#5c7f86")


class Slant(Wall):
    """The Market Road side: a runs along it from the prow."""

    def at(self, a, y, out=0.0):
        return (PE + TX * a + NX * out, y, S + TZ * a + NZ * out)

    def flat(self, k, out, a, b, y0, y1, **q):
        self.shape(k, out, [(a, y0), (b, y0), (b, y1), (a, y1)], **q)

    def shape(self, k, out, pts, **q):
        oh.even(k, 0.80, 1.0, self.y0, self.y1)
        k.quad_uv([self.at(a, y, out) for a, y in pts], [self.r.uv(self.x(a), y - self.y0, self.x(a), y - self.y0)[:2] for a, y in pts], **q)
        k.even[-1][0].append(len(k.quads))


# ------------------------------------------------------------------ painting
def masonry(w, colour=BRICK):
    op.brick(w.r, colour, lively=0.5)
    w.r.shade(ramp(w.r.noise(3.2, 2.6), 0.5, 0.85), SOOT, 0.28)


def mug(r, x, y, s=1.0):
    """A neon mug, on."""
    glow = lambda m, c: (r.light(m, c, 0.9))
    r.light(r.oval(x, y, 0.62 * s, 0.55 * s, 0.9), "#ffb050", 0.55)
    body = np.maximum(r.box(x - 0.20 * s, y - 0.28 * s, x + 0.16 * s, y + 0.18 * s) - r.box(x - 0.155 * s, y - 0.235 * s, x + 0.115 * s, y + 0.135 * s), 0)
    ear = np.maximum(r.oval(x + 0.20 * s, y - 0.05 * s, 0.15 * s, 0.16 * s) - r.oval(x + 0.20 * s, y - 0.05 * s, 0.105 * s, 0.115 * s), 0) * (r.X > x + 0.16 * s)
    r.fill("#ffb63a", np.maximum(body, ear))
    for i in range(4):
        q = np.maximum(r.oval(x - 0.17 * s + i * 0.10 * s, y + 0.23 * s, 0.075 * s, 0.075 * s) - r.oval(x - 0.17 * s + i * 0.10 * s, y + 0.23 * s, 0.035 * s, 0.035 * s), 0)
        r.fill("#fff6e0", q)
    glow(body, "#ffe0a0")


def shop_window(w, mid, wide, what):
    """What fills one opening between piers, 0.08 to 3.62 m up."""
    q = w.cut(mid - wide / 2, mid + wide / 2, FL, 3.62, "shop window")
    lo, hi = GLASS_LOW - FL, GLASS_HIGH - FL
    dark, lit = mix(TRIM, "#000000", 0.5), mix(TRIM, "#ffffff", 0.30)
    q.fill(TRIM)
    q.mottle(0.6, 0.5, 0.08)
    n = 4 if wide > 3 else 2
    for i in range(n):                                                           # the panels under the glass
        q.raised(0.12 + (q.mw - 0.12) * i / n, 0.14, (q.mw - 0.12) * (i + 1) / n, lo - 0.14, 0.04, lit=lit, dark=dark, sunk=True)
    q.shade((1 - ramp(q.Y, 0, 0.35)) * (0.5 + 0.5 * q.noise(0.3, 0.2)), "#6a5a48", 0.6)
    a, b = 0.09, q.mw - 0.09
    g = q.box(a, lo + 0.06, b, hi - 0.05)
    q.fill("#2a1d15", g)                                                         # the bar behind it: brown, a row of lamps, faces of bottles
    q.fill("#6b4426", g * ramp(q.Y, lo, hi) * 0.7)
    for i in range(max(2, int(q.mw / 1.1))):
        x = a + (b - a) * (i + 0.5) / max(2, int(q.mw / 1.1))
        q.light(q.oval(x, hi - 0.62, 0.55, 0.50, 0.9) * g, "#ffc878", 0.60)
        q.fill("#3a2a1c", q.box(x - 0.01, hi - 0.50, x + 0.01, hi - 0.05))
        q.fill("#ffe3a4", q.poly([(x - 0.15, hi - 0.66), (x + 0.15, hi - 0.66), (x + 0.05, hi - 0.50), (x - 0.05, hi - 0.50)]))
    if what == "bottles":                                                       # the backs of the bottles on the back bar
        for y in (lo + 0.10, lo + 0.82):
            q.fill("#4a2f1c", q.box(a, y - 0.05, b, y))
            x = a + 0.08
            while x < b - 0.1:
                c = ("#4d7a43", "#8a4a1c", "#a9762c", "#5c7f86", "#8c3524", "#c9b48a")[q.rng.integers(6)]
                h = q.rng.uniform(0.24, 0.36)
                q.fill(c, q.box(x - 0.042, y, x + 0.042, y + h * 0.66))
                q.fill(c, q.box(x - 0.016, y + h * 0.66, x + 0.016, y + h))
                q.light(q.box(x - 0.03, y + 0.02, x - 0.012, y + h * 0.6), "#fff0c8", 0.45)
                x += q.rng.uniform(0.095, 0.15)
    else:
        for i in range(int(q.mw / 0.9)):                                         # heads at the bar
            x = a + 0.4 + i * 0.9 + q.rng.uniform(-0.2, 0.2)
            q.fill("#1c130e", q.oval(x, lo + 0.93, 0.12, 0.15) * g)
            q.fill("#1c130e", q.oval(x, lo + 0.55, 0.27, 0.33) * g)
    if what in ("curtain", "mug", "plant"):                                      # a half curtain on a brass rail
        m = q.box(a, lo + 0.06, b, lo + 0.86)
        q.fill("#8c3a2c" if what != "plant" else "#48614a", m)
        q.shade(m * (0.5 + 0.5 * np.sin(q.X * 30 + 0.8 * np.sin(q.Y * 3))), NIGHT, 0.45)
        q.fill("#e8c46a", q.box(a, lo + 0.86, b, lo + 0.90))
    if what == "mug":
        mug(q, q.mw * 0.27, lo + 1.45, 1.35)
    if what == "plant":
        for x in (q.mw * 0.2, q.mw * 0.8):
            for i in range(11):
                d = (i - 5) * 0.075
                q.fill(("#5d8a45", "#7da657", "#476f3a")[i % 3], q.line(x, hi - 0.75, x + d, hi - 0.60 - abs(d) * 1.6 - 0.3 * (i % 2), 0.06))
            q.fill("#a5512f", q.box(x - 0.14, hi - 0.80, x + 0.14, hi - 0.62))
            q.fill("#3a2a1c", q.box(x - 0.01, hi - 0.62, x + 0.01, hi - 0.05))
    s = q.X + q.Y * 0.6
    for c, d in ((0.30, 0.12), (0.46, 0.03), (0.86, 0.10)):
        q.light(g * np.clip(1 - np.abs(s - c * q.mw * 1.3) / (d * q.mw), 0, 1) ** 0.6, "#cfe2e2", 0.26)
    q.shade(g * ramp(q.Y, hi - 0.45, hi), NIGHT, 0.6)
    q.shade(g * (1 - ramp(np.minimum(q.X - a, b - q.X), 0.0, 0.14)), NIGHT, 0.45)
    op.glows(q, a, lo + 0.06, b, hi - 0.05)
    q.fill(TRIM, q.box(q.mw / 2 - 0.045, lo, q.mw / 2 + 0.045, hi))
    q.light(q.box(q.mw / 2 - 0.045, lo, q.mw / 2 - 0.02, hi), lit, 0.6)
    t0, t1 = hi + 0.10, q.mh - 0.05                                              # little coloured panes over
    n = max(3, round(q.mw / 0.45))
    for i in range(n):
        x0, x1 = a + (b - a) * i / n + 0.02, a + (b - a) * (i + 1) / n - 0.02
        q.fill(("#c98d35", "#d8a94a", "#b87a34", "#8f9a58")[(i * 3 + int(mid)) % 4], q.box(x0, t0, x1, t1))
        q.light(q.oval((x0 + x1) / 2, (t0 + t1) / 2, 0.16, 0.2, 0.9), "#ffeab0", 0.4)
    op.glows(q, a, t0, b, t1)
    q.shade(q.box(0, q.mh - 0.16, q.mw, q.mh), NIGHT, 0.5)


def street_door(w, a, b, text=None):
    """A shut pair of doors with a light over: the way upstairs."""
    q = w.cut(a, b, FL, 3.45, "door upstairs")
    q.fill(TRIM)
    mid = q.mw / 2
    for x0, x1 in ((0.10, mid - 0.02), (mid + 0.02, q.mw - 0.10)):
        op.door(q, x0, 0.0, x1, 2.38, DOOR)
    q.fill("#1d2a30", q.box(0.14, 2.62, q.mw - 0.14, 3.24))
    op.pane(q, 0.14, 2.62, q.mw - 0.14, 3.24, warm=0.4)
    if text:
        q.letters(text, mid, 2.80, 0.24, "#e8c46a", thick=0.2, thin=0.1)
    q.shade(q.box(0, q.mh - 0.2, q.mw, q.mh), NIGHT, 0.5)


def ground(w, windows):
    r = w.r
    masonry(w)
    foot = w.cut(w.a0, w.a1, 0.0, 0.50, "stone foot")
    op.stone(foot, "#b9b1a0", h=0.25, w=0.8)
    for mid, wide, what, _ in windows:
        if w.a0 - 0.1 < mid < w.a1 + 0.1:
            r.shade(w.box(mid - wide / 2 - 0.06, mid + wide / 2 + 0.06, FL, 3.62), SOOT, 0.6)
            shop_window(w, mid, wide, what)
    w.band(3.58, 3.80, TRIM)


def sign_band(w, a, b):
    """A blank board, for whoever has the name to put on it."""
    r = w.r
    r.fill(mix(TRIM, "#000000", 0.3), w.box(a, b, 3.80, 4.20))
    m = w.box(a + 0.06, b - 0.06, 3.84, 4.16)
    r.fill("#e6dcc4", m)
    r.shade(m * r.noise(0.7, 0.3), STAIN, 0.35)
    r.fill("#b8a688", m * ramp(r.noise(0.2, 0.1, 2), 0.68, 0.85), 0.6)


def key(w, mid, head):
    r, x, y = w.r, w.x(mid), head - w.y0
    r.fill(LIME, r.poly([(x - 0.12, y - 0.02), (x + 0.12, y - 0.02), (x + 0.17, y + 0.30), (x - 0.17, y + 0.30)]))
    r.raised(x - 0.12, y, x + 0.12, y + 0.28, 0.025)


def upstairs(w, mids, floors, wide=1.40, shift=0):
    r = w.r
    masonry(w)
    for f, (y0, y1) in enumerate(((5.05, 7.00), (8.55, 10.50))):
        for i, mid in enumerate(mids):
            hang, life = floors[f][i]
            w.window(mid, y0, y1, wide, dict(trim=LIME, sash="#3b4a4c", cloth=CLOTH[(i + f * 2 + shift) % 6]), hang, life, lights=2 if wide > 1.6 else 1,
                     glow=0.35 if "lamp" in life else 0.08, name="upstairs window")
            key(w, mid, y1 + 0.02)
            r.drip(w.x(mid + 0.5), y0 - 0.16 - w.y0, r.rng.uniform(0.6, 1.4), 0.10, STAIN, 0.45)
            r.drip(w.x(mid - 0.6), y0 - 0.16 - w.y0, r.rng.uniform(0.4, 1.0), 0.08, STAIN, 0.4)
    w.band(F2, F2 + 0.14, LIME)
    w.band(F3 - 0.09, F3 + 0.09, LIME)
    for a in np.arange(w.a0 + 0.5, w.a1, 1.0):                                    # the brackets under the cornice
        r.shade(w.box(a - 0.07, a + 0.16, 11.62, 12.08), NIGHT, 0.55)
        r.fill(TRIM, w.box(a - 0.09, a + 0.09, 11.68, 12.10))
        r.light(w.box(a - 0.09, a - 0.04, 11.70, 12.10), "#ffffff", 0.25)
    w.band(11.55, 11.70, TRIM)
    r.shade(ramp(r.Y, 11.2 - w.y0, 12.1 - w.y0), NIGHT, 0.45)


def back_wall(w):
    r = w.r
    masonry(w, "#94593f")
    y = 7.18 - w.y0                                                              # what it was before the tavern
    mark = r.letters("MARKET FEED & SEED", r.mw / 2, y, 1.0, "#e2d6b8", thick=0.2, thin=0.1, gap=0.3, squeeze=1.15, alpha=0.0)
    r.fill("#e2d6b8", mark * ramp(r.noise(0.5, 0.35, 3), 0.25, 0.60), 0.62)
    for f, (y0, y1) in enumerate(((5.10, 6.90), (8.60, 10.40))):
        for i, x in enumerate((-8.50, -4.25, 0.0, 4.25, 8.20)):
            hang, life = (("blind:0.5", ()), ("none", ("boxes",)), ("card", ()), ("roller:0.5", ("cooler",)), ("lace", ("plant",)), ("sheet:flowers", ()))[(i * 5 + f * 2) % 6]
            w.window(x, y0, y1, 1.30, dict(trim=LIME, sash="#4a5450", cloth=CLOTH[(i + f) % 6]), hang, life, name="back window")
    for x in (-1.20, 3.60, 8.00):
        w.window(x, 1.25, 2.75, 1.50, dict(trim=LIME, sash="#4a5450", cloth="#8a8478"), "roller:0.6", ("bars",), name="barred window")
    w.doorway(-6.0, 1.60, FL, FL + 2.30, dict(trim=LIME), hall="#4a3a2a", name="delivery door")
    w.pipe(11.8, 0.1, 11.7, "#5d6660", 0.14)
    w.pipe(-10.6, 0.1, 11.7, "#5d6660", 0.14)
    x = w.x(-6.0) + 2.4                                                          # the kitchen fan, and what it has done
    r.fill("#8f938f", r.box(x - 0.4, 2.7, x + 0.4, 3.4))
    for i in range(6):
        r.fill("#2a2826", r.box(x - 0.34, 2.76 + i * 0.10, x + 0.34, 2.81 + i * 0.10))
    r.shade(r.oval(x, 3.9, 0.7, 1.3, 0.8), "#2a221c", 0.55)
    w.band(11.78, 11.90, LIME)
    w.grime(None, 0.5, 0.5)


def bar_things(s, p):
    """Indoors."""
    for key, name in (("wall", "tavern wall, with pictures"), ("bare", "tavern wall")):
        r = p[key] = s.place(104, 124, 3.2, 3.92, name=name)
        r.fill("#7f9c84")
        r.fill("#93ae94", ((r.X / 0.32) % 1 < 0.45), 0.7)
        r.mottle(1.2, 1.2, 0.08)
        r.fill("#8c5c3a", r.box(0, 0, 3.2, 1.30))
        for i in range(5):
            r.raised(0.06 + i * 0.64, 0.24, 0.58 + i * 0.64, 1.08, 0.035, lit="#9a6a42", dark="#24140a", sunk=True)
        r.light(r.box(0, 1.24, 3.2, 1.30), "#d8a070", 0.5)
        if key == "wall":
            oh.put_up(r, "landscape", 0.75, 2.15)
            oh.put_up(r, "antlers", 2.3, 2.35)
        r.fill("#5a3822", r.box(0, 3.70, 3.2, 3.92))
        r.light(r.oval(1.6, 2.6, 1.5, 1.1, 0.9), "#ffd890", 0.25)
    r = p["day"] = s.place(120, 72, 4.1, 2.36, name="shop window from indoors")
    r.fill(TRIM)
    m = r.box(0.08, 0.08, 4.02, 2.28)
    r.fill("#c9d6d2", m)
    r.fill("#a08a78", m * (r.Y < 1.5 + 0.25 * np.sign(np.sin(r.X * 2.6))))
    r.fill("#8d9096", r.box(0.08, 0.08, 4.02, 0.95))
    c = r.box(0.08, 0.08, 4.02, 0.92)
    r.fill("#a8503c", c)
    r.shade(c * (0.5 + 0.5 * np.sin(r.X * 30)), NIGHT, 0.4)
    r.fill("#e8c46a", r.box(0.08, 0.92, 4.02, 0.97))
    r.fill(TRIM, r.box(2.0, 0.08, 2.1, 2.28))
    r = p["back"] = s.place(288, 108, 8.0, 3.0, name="back bar")
    r.fill("#7a4c2e")
    r.mottle(1.0, 0.4, 0.12)
    r.fill("#8fa3a0", r.box(2.4, 1.15, 5.6, 2.55))                                # the mirror
    r.light(r.line(3.0, 1.2, 4.0, 2.5, 0.5, 0.2), "#ffffff", 0.3)
    r.light(r.oval(4.6, 2.2, 0.9, 0.5, 0.9), "#ffd890", 0.5)
    for a, b in ((0.25, 2.25), (5.75, 7.75)):
        r.fill("#24150c", r.box(a, 1.05, b, 2.60))
        r.light(r.oval((a + b) / 2, 2.4, 1.0, 0.7, 0.9) * r.box(a, 1.05, b, 2.6), "#ffc060", 0.35)
    for a, b, y in ((0.25, 2.25, 1.10), (0.25, 2.25, 1.62), (0.25, 2.25, 2.12), (5.75, 7.75, 1.10), (5.75, 7.75, 1.62), (5.75, 7.75, 2.12), (2.5, 5.5, 1.02)):
        r.fill("#8a5a34", r.box(a, y - 0.05, b, y))
        x = a + 0.07
        while x < b - 0.06:
            c = ("#4d7a43", "#8a4a1c", "#c98d35", "#5c7f86", "#8c3524", "#d9cba0")[r.rng.integers(6)]
            h = r.rng.uniform(0.26, 0.40)
            r.fill(c, r.box(x - 0.04, y, x + 0.04, y + h * 0.66))
            r.fill(c, r.box(x - 0.016, y + h * 0.66, x + 0.016, y + h))
            r.fill("#efe2bd", r.box(x - 0.04, y + h * 0.18, x + 0.04, y + h * 0.42), 0.8)
            x += r.rng.uniform(0.10, 0.15)
    for i in range(8):
        r.raised(0.1 + i, 0.12, 0.9 + i, 0.86, 0.04, lit="#a87046", dark="#1a0e06", sunk=True)
    r.light(r.box(0, 0.90, 8, 0.96), "#e0b080", 0.5)
    r.fill("#1a1c1e", r.box(6.0, 2.62, 7.3, 2.98))                                 # the game is on
    r.fill("#5f9a58", r.box(6.05, 2.65, 7.25, 2.95))
    r.fill("#f1ecdc", r.box(6.6, 2.65, 6.63, 2.95))
    mug(r, 4.0, 2.76, 0.42)
    r = p["bar"] = s.place(256, 32, 8.0, 0.96, name="bar front")
    r.fill("#8c5a36")
    r.mottle(0.8, 0.3, 0.1)
    for i in range(10):
        r.raised(0.06 + i * 0.8, 0.22, 0.74 + i * 0.8, 0.80, 0.04, lit="#a87046", dark="#1e1008", sunk=True)
    r.fill("#d8a94a", r.box(0, 0.12, 8, 0.17))
    r.fill("#3a2414", r.box(0, 0.86, 8, 0.96))
    r.shade((1 - ramp(r.Y, 0, 0.3)) * r.noise(0.3, 0.2), NIGHT, 0.6)
    r = p["bartop"] = s.place(256, 32, 8.0, 0.96, name="bar top")
    r.fill("#a86c40")
    r.mottle(0.9, 0.12, 0.16)
    r.light(r.box(0, 0.3, 8, 0.55) * r.noise(1.2, 0.2), "#ffd0a0", 0.25)
    for i in range(15):
        x, y = 0.3 + i * 0.52, r.rng.uniform(0.18, 0.6)
        r.fill("#d9c9a4", r.box(x - 0.055, y - 0.055, x + 0.055, y + 0.055))
        if i % 3:
            r.fill("#e0a030", r.oval(x, y, 0.042, 0.042))
            r.fill("#fff4d8", r.oval(x, y, 0.028, 0.028))
    r = p["seat"] = s.place(120, 26, 5.2, 1.0, name="bench leather")
    r.fill("#b0433a")
    r.mottle(0.5, 0.4, 0.14)
    for x in np.arange(0.65, 5.2, 0.65):
        r.shade(r.box(x - 0.015, 0, x + 0.015, 1.0), NIGHT, 0.6)
    for x in np.arange(0.325, 5.2, 0.65):
        for y in (0.3, 0.7):
            r.shade(r.oval(x, y, 0.045, 0.045, 0.6), NIGHT, 0.35)
    r.fill("#c9c4b6", r.line(3.68, 0.52, 4.08, 0.47, 0.08))                         # tape over a split
    r = p["column"] = s.place(12, 110, 0.24, 3.94, name="iron column")
    r.fill("#5a6664")
    for x in (0.06, 0.12, 0.18):
        r.light(r.box(x - 0.012, 0.4, x + 0.004, 3.5), "#ffffff", 0.25)
    for y in (0.0, 0.32, 3.45, 3.7):
        r.fill("#a8843c", r.box(0, y, 0.24, y + 0.07))
    r = p["leaf"] = s.place(34, 82, 0.92, 2.38, name="tavern door")
    op.door(r, 0, 0, 0.92, 2.38, DOOR, lights=False)
    r = p["rear"] = s.place(44, 76, 1.32, 2.26, name="delivery door leaf")
    op.door(r, 0, 0, 1.32, 2.26, "#4a5450", glass=False)


def paint(png):
    s = Sheet(1024, 1280, ss=4, seed=1906)
    p = {}
    r = p["floor"] = s.place(1024, 48, 38.4, 2.4, wrap=True, name="tavern floor")
    oh.planks(r, "#b98a58", 0.15, 0.6)
    r.shade(ramp(r.noise(1.6, 0.6), 0.55, 0.8), SOOT, 0.25)
    r = p["tin"] = s.place(1024, 48, 38.4, 2.4, wrap=True, name="tin ceiling")
    r.fill("#dcc896")                                                            # it was cream, a hundred years of cigars ago
    r.mottle(2.4, 1.0, 0.10)
    u, v = (r.X / 0.6) % 1 - 0.5, (r.Y / 0.6) % 1 - 0.5
    d = np.maximum(np.abs(u), np.abs(v))
    r.shade((d > 0.46).astype(np.float32), STAIN, 0.6)
    r.light((np.abs(np.sqrt(u * u + v * v) - 0.28) < 0.05).astype(np.float32), "#fff6dc", 0.35)
    p["west0"] = Wall(s, "west", N, WEST_CUT, 0.0, F2, 512, "west street, alley end")
    p["west1"] = Wall(s, "west", WEST_CUT, S, 0.0, F2, 456, "west street, point end")
    p["diag0"] = Slant(s, "diagonal", 0.0, DIAG_CUT, 0.0, F2, 672, "market road, point end")
    p["diag1"] = Slant(s, "diagonal", DIAG_CUT, LONG, 0.0, F2, 536, "market road, alley end")
    for n, windows in (("west0", WEST), ("west1", WEST), ("diag0", DIAG), ("diag1", DIAG)):
        ground(p[n], windows)
    street_door(p["west0"], -14.10, -11.58, "ROOMS")
    street_door(p["diag1"], 30.80, 33.40, "111")
    sign_band(p["west0"], -10.8, WEST_CUT + 0.06)
    sign_band(p["west1"], WEST_CUT - 0.06, 13.6)
    sign_band(p["diag0"], 1.0, DIAG_CUT + 0.06)
    sign_band(p["diag1"], DIAG_CUT - 0.06, 30.8)
    for n in ("west0", "west1", "diag0", "diag1"):
        p[n].grime(F2, 0.4)
    p["westup"] = Wall(s, "west", N, S, F2, TOP, 720, "west street upstairs")
    upstairs(p["westup"], (-12.60, -9.40, -5.80, -2.20, 1.40, 5.00, 8.60, 12.20), UP_WEST)
    p["diagup"] = Slant(s, "diagonal", 0.0, LONG, F2, TOP, 884, "market road upstairs")
    upstairs(p["diagup"], (3.30, 6.60, 9.90, 13.20, 16.50, 19.80, 23.10, 26.40, 29.70, 33.00), UP_DIAG, shift=3)
    w = p["prow"] = Wall(s, "south", W, PE, 0.0, F2, 126, "the point, street")
    masonry(w)
    op.stone(w.cut(W, PE, 0.0, 0.50, "stone foot"), "#b9b1a0", h=0.25, w=0.8)
    r = w.r
    r.fill(LIME, w.box(PX - 1.40, PX + 1.40, 0.0, 3.66))
    r.mottle(0.6, 0.6, 0.05)
    r.fill("#33251a", w.box(PX - 1.0, PX + 1.0, FL, FL + 2.44))
    q = w.cut(PX - 1.0, PX + 1.0, 2.52, 3.40, "fanlight")
    q.fill(TRIM)
    for i in range(7):                                                           # a sunburst
        a0, a1 = math.radians(180 * i / 7 + 3), math.radians(180 * (i + 1) / 7 - 3)
        q.fill(("#c98d35", "#e0b458", "#b87a34")[i % 3], q.poly([(1.0 + 0.2 * math.cos(a0), 0.14 + 0.15 * math.sin(a0)), (1.0 + 0.92 * math.cos(a0), 0.14 + 0.68 * math.sin(a0)),
                                                                 (1.0 + 0.92 * math.cos(a1), 0.14 + 0.68 * math.sin(a1)), (1.0 + 0.2 * math.cos(a1), 0.14 + 0.15 * math.sin(a1))]))
    op.glows(q, 0.08, 0.14, 1.92, 0.80)
    sign_band(w, W + 0.22, PE - 0.22)
    w.band(3.66, 3.80, LIME)
    w.grime(F2, 0.4)
    p["prowup"] = Wall(s, "south", W, PE, F2, TOP, 118, "the point, upstairs")
    upstairs(p["prowup"], (PX,), ((("blind:0.4", ("plant", "lamp")),), (("lace", ("cat", "lamp")),)), 1.80)
    p["north"] = Wall(s, "north", W, E, 0.0, 11.90, 440, "alley side")
    back_wall(p["north"])
    r = p["cornice"] = s.place(200, 12, 9.0, 0.54, name="cornice")
    r.fill(TRIM)
    r.light(r.box(0, 0.40, 9, 0.54), "#ffffff", 0.30)
    r.shade(r.box(0, 0.30, 9, 0.35), NIGHT, 0.6)
    for a in np.arange(0, 9, 0.3):
        r.light(r.box(a, 0.08, a + 0.15, 0.26), "#cfe0e0", 0.22)
    r = p["belt"] = s.place(200, 10, 9.0, 0.26, name="stone course")
    op.stone(r, LIME, h=0.26, w=1.5)
    r = p["crest"] = s.place(132, 58, PE - W, 1.60, name="crest on the point")
    op.brick(r, BRICK, lively=0.5)
    r.fill(LIME, r.oval(1.8, 0.62, 0.44, 0.44))
    r.fill("#6d4433", r.oval(1.8, 0.62, 0.34, 0.34))
    r.letters("1906", 1.8, 0.54, 0.20, "#efe4c6", thick=0.22, thin=0.12, serif=False)
    r.shade(ramp(r.Y, 0.95, 1.16) * r.box(0, 0, 3.6, 1.16), NIGHT, 0.5)
    r = p["tar"] = s.place(100, 120, 25.0, 30.0, name="roof")
    op.tar(r, 3.0)
    bar_things(s, p)
    p.update(oh.swatches(s, dict(lime=LIME, trim=TRIM, wood="#8c5a36", brass="#c4963f", shade="#ffe2a0", stone="#a5a196", mortar="#8d6a55")))
    s.save(png)
    return s, p


# ------------------------------------------------------------------ shape
def outline(d, flush=False):
    """The wedge, d metres out from its walls (less than 0: inside them), from the point's left corner round to the right as you
    see it. flush: but no further than the alley wall, whatever d is."""
    f = lambda z: PE + (d - NZ * (z - S)) / NX
    z = N if flush else N - d
    return [(W - d, S + d), (f(S + d), S + d), (f(z), z), (W - d, z)]


def course(k, piece, d, y0, y1, plain, sides=(0, 1, 3), inner=0.0, big=9.0, under=True, top=True):
    """Something running round the streets, sticking d out from the wall: its face, and what shows from below and above."""
    o, i, w = outline(d, True), outline(inner, True), outline(0.0, True)
    for n in sides:
        a, b = np.array(o[n]), np.array(o[(n + 1) % 4])
        long = np.linalg.norm(b - a)
        m = max(1, round(long / big))
        for j in range(m):
            q, t = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
            k.quad([(q[0], y0, q[1]), (t[0], y0, t[1]), (t[0], y1, t[1]), (q[0], y1, q[1])], piece.uv(0, 0, min(piece.mw, long / m), piece.mh))
        c, e = i[n], i[(n + 1) % 4]
        if under:
            c0, e0 = w[n], w[(n + 1) % 4]
            k.quad([(c0[0], y0, c0[1]), (e0[0], y0, e0[1]), (b[0], y0, b[1]), (a[0], y0, a[1])], plain)
        if top:
            k.quad([(a[0], y1, a[1]), (b[0], y1, b[1]), (e[0], y1, e[1]), (c[0], y1, c[1])], plain)
    if top:                                                                      # its two ends, seen from the alley
        k.north(i[2][0], o[2][0], y0, y1, N, plain)
        k.north(o[3][0], i[3][0], y0, y1, N, plain)


def outside(k, p, far, glass):
    tr, li = p["trim"].uv(), p["lime"].uv()
    holes = {"west": [], "diag": []}
    for side, windows in (("west", WEST), ("diag", DIAG)):
        for mid, wide, _, real in windows:
            if glass and real and not far:
                holes[side].append((mid, wide - 0.18, GLASS_LOW + 0.06, GLASS_HIGH - 0.05))
    p["west0"].holed(k, W, holes["west"])
    p["west1"].holed(k, W, holes["west"])
    p["diag0"].holed(k, 0.0, holes["diag"])
    p["diag1"].holed(k, 0.0, holes["diag"])
    p["westup"].holed(k, W)
    p["diagup"].holed(k, 0.0)
    front, back = (PX, 2.0, FL, FL + 2.44), (-6.0, 1.6, FL, FL + 2.30)
    p["prow"].holed(k, S, () if far else [front])
    p["prowup"].holed(k, S)
    p["north"].holed(k, N, () if far else [back])
    course(k, p["cornice"], 0.56, 12.04, 12.58, tr, inner=0.0 if far else -T)
    course(k, p["belt"], 0.14, F2 - 0.13, F2 + 0.13, li, top=not far, under=not far, big=9.0 if not far else 40.0)
    if not far:
        course(k, p["belt"], 0.10, F3 - 0.09, F3 + 0.09, li)
        course(k, p["cornice"], 0.09, 3.58, 3.80, tr, sides=(1, 3))
    # the roof behind its parapet
    ins = outline(0.0 if far else -T)                                            # far off it has no parapet: the roof lies level with the cornice
    c = p["tar"]
    k.quad_uv([(x, 12.58 if far else ROOF, z) for x, z in ins], [c.uv(x - W, S - z, x - W, S - z)[:2] for x, z in ins])
    if far:
        k.north(W, E, 11.90, 12.58, N, p["mortar"].uv())
    else:
        side = outline(-T, True)
        k.north(W, W + T, 11.90, 12.04, N, p["mortar"].uv())
        k.north(side[2][0], E, 11.90, 12.04, N, p["mortar"].uv())
        for n in (0, 1, 2, 3):
            (x0, z0), (x1, z1) = (ins if n == 2 else side)[(n + 1) % 4], (ins if n == 2 else side)[n]
            y = 11.90 if n == 2 else 12.58
            k.quad([(x0, ROOF, z0), (x1, ROOF, z1), (x1, y, z1), (x0, y, z0)], p["mortar"].uv())
        k.quad([(E, 11.90, N), (W, 11.90, N), (ins[3][0], 11.90, ins[3][1]), (ins[2][0], 11.90, ins[2][1])], li)
    # the crest on the point
    cr = p["crest"]
    k.box(W, PE, TOP, 13.62, 14.58, 15.04, cr.uv(0, 0, 3.6, 1.12), "NSEW", uvs={"E": cr.uv(0, 0, 0.5, 1.12), "W": cr.uv(0, 0, 0.5, 1.12)})
    k.box(W - 0.15, PE + 0.15, 13.62, 13.82, 14.50, 15.14, li, "NSEWU" if far else "NSEWUD")
    k.box(PX - 1.1, PX + 1.1, 13.82, 14.17, 14.60, 15.07, cr.uv(0.2, 1.12, 2.4, 1.55), "NS" if far else "NSEWU", uvs={"U": li})
    # the way in
    if far:
        return
    for x in (PX - 1.18, PX + 1.18):
        k.box(x - 0.17, x + 0.17, 0.0, 3.42, S, S + 0.13, li, "SEW")
    k.box(PX - 1.42, PX + 1.42, 3.42, 3.66, S, S + 0.17, li, "SEWUD")
    oh.jambs(k, tr, "south", PX - 1.0, PX + 1.0, FL, FL + 2.44, S, T, p["stone"].uv())
    oh.jambs(k, li, "north", -6.8, -5.2, FL, FL + 2.30, N, T, p["stone"].uv())
    k.box(-7.05, -4.95, 0, FL, N - 1.0, N, p["stone"].uv(), "NEWU")
    for y0, y1 in ((5.05, 7.00), (8.55, 10.50)):                                 # the window over the door has a real sill and hood
        k.box(PX - 1.05, PX + 1.05, y0 - 0.16, y0, S, S + 0.14, li, "SEWUD")
        k.box(PX - 1.05, PX + 1.05, y1 + 0.02, y1 + 0.20, S, S + 0.12, li, "SEWUD")
    o = outline(0.0)
    for n in range(4):
        (x0, z0), (x1, z1) = o[n], o[(n + 1) % 4]
        k.quad([(x0, -0.45, z0), (x1, -0.45, z1), (x1, 0.0, z1), (x0, 0.0, z0)], p["stone"].uv())


def place(side, a, deep):
    """A point a along one of the two shop fronts, deep metres in from its face: (x, z)."""
    return (W + deep, a) if side == "west" else (PE + TX * a - NX * deep, S + TZ * a - NZ * deep)


def inside(k, p, glass):
    k.start_inside()
    y0 = FL + 0.024
    ins = outline(-T)
    # floor and ceiling in ten strips, each cut off by Market Road
    z1, z0, n = S - T, N + T, 10
    f = lambda z: PE + (-T - NZ * (z - S)) / NX
    for i in range(n):
        a, b = z1 + (z0 - z1) * i / n, z1 + (z0 - z1) * (i + 1) / n
        k.strip([(W + T, y0, a), (f(a), y0, a), (f(b), y0, b), (W + T, y0, b)], p["floor"], "painted", start=i * 7.3)
        k.strip([(W + T, CEIL, b), (f(b), CEIL, b), (f(a), CEIL, a), (W + T, CEIL, a)], p["tin"], "painted")
    # the four walls
    r = p["wall"]
    from oc_game import wall_pieces

    def paper(side, a0, a1, holes):
        r = p["wall"]
        m = max(1, round((a1 - a0) / r.mw))
        w = (a1 - a0) / m
        for i in range(m):
            b0, r = a0 + w * i, p["wall" if i % 4 == 1 else "bare"]
            for q0, q1, h0, h1 in wall_pieces(b0, b0 + w, y0, CEIL, holes):
                (xa, za), (xb, zb) = place(side, q1, T), place(side, q0, T)
                t0, t1 = r.mw - (q1 - b0) / w * r.mw, r.mw - (q0 - b0) / w * r.mw
                oh.even(k, 0.86, 0.98, y0, CEIL)
                k.quad([(xa, h0, za), (xb, h0, zb), (xb, h1, zb), (xa, h1, za)], r.uv(t0, h0 - y0, t1, h1 - y0))
                k.even[-1][0].append(len(k.quads))
    low, high = GLASS_LOW + 0.06, GLASS_HIGH - 0.05
    cut = {side: [(m, w - 0.18, low, high) for m, w, _, real in ws if real] if glass else [] for side, ws in (("west", WEST), ("diag", DIAG))}
    u_end = (S - T - S) / TZ                                                     # where the inner corner falls, measured along Market Road
    paper("west", N + T, S - T, cut["west"])
    paper("diag", u_end + 0.02, LONG - 0.55, cut["diag"])
    oh.papers(k, r, "north", W + T, ins[1][0], S - T, y0, CEIL, [(PX, 2.0, 0, FL + 2.44)])
    for x0, x1, what in ((W + T, -4.6, "bare"), (-4.6, -1.4, "wall"), (-1.4, 5.0, "bare"), (5.0, 8.2, "wall"), (8.2, ins[2][0], "bare")):
        oh.papers(k, p[what], "south", x0, x1, N + T, y0, CEIL, [(-6.0, 1.6, 0, FL + 2.30)] if x0 < -6 else [])
    day, tr, wood = p["day"].uv(), p["trim"].uv(), p["wood"].uv()
    k.panes = []
    for side, windows in (("west", WEST), ("diag", DIAG)):
        for i, (mid, wide, _, real) in enumerate(windows):
            a, b = mid - wide / 2 + 0.09, mid + wide / 2 - 0.09
            q = lambda u, y, d: (lambda t: (t[0], y, t[1]))(place(side, u, d))
            if not glass:
                if real:
                    k.thin.add(len(k.quads))
                    k.quad([q(b, low - 0.08, T + 0.02), q(a, low - 0.08, T + 0.02), q(a, high + 0.08, T + 0.02), q(b, high + 0.08, T + 0.02)], day)
                continue
            if not real:
                continue
            k.quad([q(a, low, 0), q(b, low, 0), q(b, low, T), q(a, low, T)], wood)                       # sill, head, two sides
            k.quad([q(a, high, T), q(b, high, T), q(b, high, 0), q(a, high, 0)], tr)
            k.quad([q(a, low, 0), q(a, low, T), q(a, high, T), q(a, high, 0)], tr)
            k.quad([q(b, low, T), q(b, low, 0), q(b, high, 0), q(b, high, T)], tr)
            for d, s in ((0.10, 1), (0.20, -1)):                                 # the bar down the middle, from both sides
                l, e = (mid - 0.045, mid + 0.045)[::s]
                k.quad([q(l, low, d), q(e, low, d), q(e, high, d), q(l, high, d)], tr)
            k.panes.append(("pane_%s_%d" % ("side" if side == "west" else "front", i + 1), [q(a, low, 0.15), q(b, low, 0.15), q(b, high, 0.15), q(a, high, 0.15)]))
    # the bar, and what stands behind it
    k.plate("east", -3.5, 4.5, y0, 3.0 + y0, W + T, p["back"].uv(), proud=0.04)
    k.box(-11.275, -10.325, y0, 1.04, -3.5, 4.5, p["bar"].uv(), "EWNS", uvs={"N": wood, "S": wood})
    k.quad([(-10.325, 1.04, 4.5), (-10.325, 1.04, -3.5), (-11.275, 1.04, -3.5), (-11.275, 1.04, 4.5)], p["bartop"].uv())
    br = p["brass"].uv()
    for z in (-1.4, 2.4):
        k.box(-10.95, -10.87, 1.04, 1.42, z - 0.32, z + 0.32, br, "NSEWU")
    for x, za, zb in ((-6.20, -8.10, -2.90), (-1.00, -8.80, -4.20)):              # two long high-backed benches, back to back
        se = p["seat"]
        k.box(x - 0.08, x + 0.08, y0, 1.72, za, zb, wood, "NSU")
        for d, way in ((1, k.east), (-1, k.west)):
            way(za, zb, 0.52, 1.72, x + d * 0.08, se.uv())
            way(za, zb, y0, 0.52, x + d * 0.45, wood)
            lo, hi = sorted((x + d * 0.08, x + d * 0.45))
            k.quad([(hi, 0.52, zb), (hi, 0.52, za), (lo, 0.52, za), (lo, 0.52, zb)], se.uv(0, 0, 5.2, 0.45))
            for z, s in ((za, k.north), (zb, k.south)):
                s(lo, hi, y0, 0.52, z, wood)
    for x, z in ((-8.60, 4.0), (-8.60, -2.5), (-8.60, -9.0), (-3.50, -2.5), (-3.50, -9.0), (2.0, -9.0)):
        k.box(x - 0.12, x + 0.12, y0, CEIL, z - 0.12, z + 0.12, p["column"].uv(), "NSEW")
    sh = p["shade"].uv()                                                         # lamps: over the bar, over the benches, by Market Road
    for x, z in ((-10.8, 3.2), (-10.8, 0.5), (-10.8, -2.2), (-8.6, 8.0), (-3.6, -5.5), (-3.6, -11.5), (1.4, -6.5), (4.5, -11.5)):
        a, b = [(-0.07, 0.07), (0.07, 0.07), (0.07, -0.07), (-0.07, -0.07)], [(-0.26, 0.26), (0.26, 0.26), (0.26, -0.26), (-0.26, -0.26)]
        for i in range(4):
            j = (i + 1) % 4
            k.quad([(x + b[i][0], 2.62, z + b[i][1]), (x + b[j][0], 2.62, z + b[j][1]), (x + a[j][0], 2.92, z + a[j][1]), (x + a[i][0], 2.92, z + a[i][1])], br)
        k.quad([(x + q[0], 2.62, z + q[1]) for q in reversed(b)], sh)
        for w in ("E", "W"):
            k.box(x - 0.012, x + 0.012, 2.90, CEIL, z - 0.012, z + 0.012, tr, w)
    for d in (-1, 1):
        oh.leaf(k, p["leaf"], "z", PX + d * 0.94, 13.70, 14.62, y0, FL + 2.39, 0.03, 13.70)
    oh.leaf(k, p["rear"], "z", -5.28, -14.64, -13.32, y0, FL + 2.28, 0.03, -13.32)


def indoors(q):
    x, y, z = q
    if FL < y < CEIL + 0.05 and W + T - 0.02 < x and NX * (x - PE) + NZ * (z - S) < -T + 0.03 and N + T - 0.02 < z < S - T + 0.02:
        return 1.0 + 0.14 * min(1.0, max(0.0, z) / 12)
    return None


def model(s, p, far, glass):
    k = Skin(s)
    outside(k, p, far, glass)
    if not far:
        inside(k, p, glass)
    oh.bake(k, strength=0.28 if far else 0.6, inside=None if far else indoors, inset=1.5 if far else 0.7)
    return k


def make_glass(k):
    """The panes in one mesh of one surface, and an empty at each, in the way of oc_painter_main.glass_make()."""
    import bpy
    verts, faces, uvs = [], [], []
    for i, (name, pts) in enumerate(k.panes):
        a = np.array(pts)
        wide, high, mid = float(np.linalg.norm(a[1] - a[0])), float(a[2][1] - a[1][1]), a.mean(axis=0)
        verts += [(x, -z, y) for x, y, z in pts]
        faces.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
        u = (1.0, 0.0) if i % 2 else (0.0, 1.0)
        uvs += [(u[0], 0), (u[1], 0), (u[1], 1), (u[0], 1)]
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = (mid[0], -mid[2], mid[1])
        e.rotation_euler[2] = math.atan2(-(a[1][2] - a[0][2]), a[1][0] - a[0][0])
        e.scale = (wide, 1.0, high)
    mesh = bpy.data.meshes.new("glass")
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for i, u in enumerate(uvs):
        layer.data[i].uv = u
    mesh.update()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("glass", mesh))
    m = bpy.data.materials.new("glass_clear")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = 0.25, 0.0
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    path = os.path.join(HERE, "data", "kit_shopfront_pane.png")
    t.image = bpy.data.images.load(op.hand_path(path) if os.path.exists(op.hand_path(path)) else path)
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    mesh.materials.append(m)


def lit_too(name, other, near=False):
    """The glass one lists the same windows under its own name; near, without the room, which light_room() adds."""
    d = os.path.join(HERE, "data")
    with open(os.path.join(d, name + "_lit.json"), encoding="utf-8") as f:
        text = f.read()
    if near and ',\n        "rooms"' in text:
        at = text.index(',\n        "rooms"')
        text = text[:at] + text[text.rindex("]") + 1:]
    json.loads(text)
    with open(os.path.join(d, other + "_lit.json"), "w", encoding="utf-8") as f:
        f.write(text.replace('"%s"' % name, '"%s"' % other))


def light_room(name, p):
    """The tavern's own pieces of the image, to light all together or not at all, the way Main's shops list theirs. The painted
    windows keep their places in the list in the glass one too, so its numbers match the far copy's: those patches are not drawn."""
    path = os.path.join(HERE, "data", name + "_lit.json")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    rows = [list(p[n].rect[:2]) + [p[n].rect[0] + p[n].rect[2], p[n].rect[1] + p[n].rect[3]]
            for n in ("floor", "tin", "wall", "bare", "back", "bar", "bartop", "seat", "column", "shade")]
    at = text.rindex("]")
    text = text[:at + 1] + ',\n        "rooms": [\n          %s\n        ]' % json.dumps([[int(v) for v in q] for q in rows]) + text[at + 1:]
    json.loads(text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def build():
    import kit_flatiron as today
    import oc_build as oc
    root = os.path.dirname(HERE)
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    s = None
    for glass in KINDS:
        name = NAME + ("_glass" if glass else "")
        solid = op.borrow_solid(today, name)
        if s is None:
            s, p = paint(png)
            s.save(png.replace("_sheet", "_far_sheet"), shrink=4)
        k = model(s, p, False, glass)
        k.make(name, png, part="outside")
        k.make("inside", png, part="inside")
        if glass:
            make_glass(k)
            lit_too(NAME, name, near=True)
            lit_too(NAME + "_far", name + "_far")
        light_room(name, p)
        solid.name = "solid-colonly"
        print("OC_BUILD   of which outside %d, inside %d, glass %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner), 2 * len(k.panes)))
        op.export_painted(name, root, "The painted Flatiron. One role, `painted`, in its own colours: not for a block to tint. The rooms are a part of their own, `inside`. "
                          "Same solid shape as kit_flatiron." + (" Ten shop windows are see-through: `glass` is one surface, `glass_clear`, with an empty at each pane (pane_*); show "
                                                                 "`inside` whenever this model is shown." if glass else ""))
        oc.reset()
        k = model(s, p, True, False)
        k.make(name + "_far", png.replace("_sheet", "_far_sheet"))
        op.export_painted(name + "_far", root, "The painted Flatiron from far off: the same picture a quarter the size, one surface. No solid shape.")
        oc.reset()


if __name__ == "__main__":
    build()
