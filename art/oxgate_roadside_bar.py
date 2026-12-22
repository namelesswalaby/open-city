"""Oxgate: the bar on the south highway, painted (`oxgate_roadside_bar`).

    python3 art/build.py oxgate_roadside_bar

The Jake Brake, 1962, kept by a trucker who stopped: a painted block taproom under a tin roof, a timber porch with a
ramp, a sign on posts with the truck's own air horns on it, a pine pool room built on the side and a cold store
behind. Inside: a long bar and stools, a booth, a jukebox, a pool table under a red lamp.

Walls, roofs, porch, rails, sign, horns, bar, stools, booth and pool table are shapes. Windows and their neon, bottles,
number plates, the cold store's door, boards and lettering are paint.

Game axes (x east, y up, z south), front to the south, zero at the ground.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_roadside_bar"
X0, X1, X2, Z0, Z1 = -6.8, 4.4, 8.1, -5.2, 3.8                            # the taproom; the pool room east of it
AZ0, AZ1, ZP, PX = -4.2, 4.55, 6.1, 2.7                                   # the pool room front and back; the porch's edge
D, T, TA, HALL, C1, C2 = 0.16, 0.26, 0.24, 3.48, 3.38, 2.74               # the floor, walls, eaves, ceilings
RZ, RY, EY, HZ = -0.7, 5.03, 3.55, 4.74                                   # ridge and eaves


def lean(x):
    return 3.4 - 0.108 * (x - X1)


PLAIN = {
    "timber": "#6f5136", "oak": "#54371f", "steel": "#8b9399", "iron": "#26292d", "chrome": "#c4ccd2", "vinyl": "#a12d26", "red": "#a8322a", "plaster": "#cfc3a8", "lamp": "#ffefb2", "reveal": "#737a6c",
    "frame": "#6f5136", "kerb": "#8f8a80", "cream": "#e6dcc2", "felt": "#256b42", "shade": "#8c2620",
}


def bottles(r, x0, x1, y, h, step=0.1):
    for x in np.arange(x0 + step / 2, x1 - step / 3, step):
        if r.rng.random() < 0.9:
            c = ("#5a3a1c", "#2f5a3a", "#c98a2c", "#8c3f2a", "#d9d2b4", "#3a4a5a")[int(r.rng.integers(6))]
            t = h * r.rng.uniform(0.75, 1.0)
            r.fill(c, r.box(x - 0.033, y, x + 0.033, y + t * 0.62) + r.box(x - 0.012, y, x + 0.012, y + t))
            r.fill("#e9dfc0", r.box(x - 0.03, y + t * 0.16, x + 0.03, y + t * 0.42))


def neon(r, word, x, y, h, c):
    """A word in tube: the glow on the glass, then the tube."""
    w = h * 0.62 * len(word)
    r.light(np.clip(1.3 - np.hypot((r.X - x) / (w * 0.75), (r.Y - y - h / 2) / (h * 1.5)), 0, 1), c, 0.6)
    r.letters(word, x, y, h, c, thick=0.16, thin=0.14, gap=0.3, serif=False)
    r.letters(word, x, y + h * 0.02, h * 0.96, "#fff2dc", thick=0.06, thin=0.05, gap=0.42, serif=False)


def taproom(word, c, pool=False):
    def inside(r, x0, y0, x1, y1):
        """A dark room with a bright bar at the back of it, somebody's hat, and a word in the glass."""
        r.fill("#4a2f1a", r.box(x0, y0, x1, y1), 0.75)
        r.fill("#c98f3a", r.box(x0, y0 + 0.36, x1, y0 + 0.72), 0.75)
        if pool:
            r.fill("#256b42", r.box(x0 + 0.2, y0 + 0.12, x1 - 0.2, y0 + 0.24))
            r.fill("#a12d26", r.poly([(x0 + 0.5, y1 - 0.42), (x1 - 0.5, y1 - 0.42), (x1 - 0.66, y1 - 0.22), (x0 + 0.66, y1 - 0.22)]))
            r.light(r.box(x0 + 0.5, y1 - 0.45, x1 - 0.5, y1 - 0.42), "#ffefb2", 1.0)
        else:
            bottles(r, x0, x1, y0 + 0.38, 0.28)
            r.fill("#2f1d10", r.box(x0, y0, x1, y0 + 0.2))
            a = x0 + (x1 - x0) * 0.76
            r.fill("#3f4a5a", r.oval(a, y0 + 0.24, 0.2, 0.22))
            r.fill("#b98a68", r.oval(a, y0 + 0.50, 0.075, 0.1))
            r.fill("#c9a86a", r.oval(a, y0 + 0.58, 0.17, 0.03) + r.box(a - 0.08, y0 + 0.58, a + 0.08, y0 + 0.68))
        neon(r, word, (x0 + x1) / 2, y0 + (0.78 if not pool else 0.36), 0.24, c)
    return inside


def paint(b):
    k = {}

    def sage(r):
        r.blocks("#dcd9cd", 0.4, 0.2, 0.012, np.array(op.rgb("#b4b1a4"), np.float32), vary=0.05, offset=0.5)
        r.mottle(1.6, 1.0, 0.08)
        r.shade(r.box(0, 0, r.mw, 0.9) * op.ramp(-r.Y, -0.9, 0.0), "#7a6a50", 0.6)
        cv.runs(r, 22, r.mh, (0.4, 1.8), "#6b675c", 0.4)

    def pine(r):
        cv.boards(r, "#94693f", 0.17, long=5)
        r.shade(r.box(0, 0, r.mw, 0.7) * op.ramp(-r.Y, -0.7, 0.0), op.STAIN, 0.55)
        cv.runs(r, 14, r.mh, (0.4, 1.5), "#4a3018", 0.35)

    def ribbed(r):
        r.fill("#8f98a0")
        f = (r.X / 0.12) % 1.0
        r.shade((f < 0.3) * 1.0, op.SOOT, 0.4)
        r.light((f > 0.8) * 1.0, "#ffffff", 0.3)
        r.shade(r.box(0, 0, r.mw, 0.5) * op.ramp(-r.Y, -0.5, 0.0), op.RUST, 0.6)
        cv.runs(r, 12, r.mh, (0.4, 1.6), op.RUST, 0.35)
    cv.strips(b, 24, {
        "block": (3.56, 30, sage, "wall", "zero"), "pine": (3.4, 30, pine, "painted", "zero"), "ribbed": (2.9, 26, ribbed, "painted", "zero"),
        "lined": (3.3, 26, lambda r: cv.lined(r, "#6b4526", "#a2703e", 1.05, matchboard=True, rail="#3a2413", top=None, skirting="#2f1d10")),
        "boards": (1.8, 28, lambda r: cv.boards(r, "#7a5533", 0.12)), "deck": (1.4, 28, lambda r: cv.boards(r, "#85694c", 0.16)), "concrete": (1.5, 22, lambda r: cv.ground(r, "#969289", joint=1.5)),
        "tin": (2.6, 26, lambda r: cv.seamed(r, "#7c858b", every=0.3, stain="#7a4a2c")), "rust": (2.6, 26, lambda r: cv.seamed(r, "#7a5240", every=0.3, stain="#4a2a1c"))})
    for q in ("tin", "rust", "ribbed"):
        b.paints[q].slide = 0.0

    kw = dict(trim="#6f5136", warm="#7a4a24", dark="#2f1d10", sill=0.12, head=0.09, sides=0.08)
    inn = inner_window(b, 1.8, 1.15, 2, 1, frame="#6f5136", wall="#a2703e", px=26, meet=None, seed=1.0, land="#8d8a70", name="window inside")
    k["beer"] = cv.shop_window(b, 2.1, 1.2, taproom("BEER", "#ff5a42"), "#54371f", 2, px=52, name="beer window", seed=0.3, **kw)
    k["open"] = cv.shop_window(b, 1.55, 1.14, taproom("OPEN", "#ffb43a"), "#54371f", 2, px=50, name="open window", seed=1.4, **kw)
    k["pool"] = cv.shop_window(b, 1.8, 1.14, taproom("POOL", "#5ad0c0", True), "#54371f", 2, px=50, name="pool window", seed=2.2, **kw)
    k["slit"] = outer_window(b, 1.5, 0.6, 3, 1, "#54371f", "#8b8676", px=36, blinds=(), seed=2.0, glow=0.5, joints=0, meet=None, name="high window")
    k["in"] = inn

    r = b.piece(5.4, 0.62, 56, name="porch sign")
    cv.signboard(r, "THE JAKE BRAKE", "#ece2c8", "#a8322a", edge="#54371f", second="PARK IT", serif=True)
    k["fascia"] = r
    r = b.piece(2.4, 1.32, 64, name="road sign")
    r.fill("#a8322a")
    r.fill("#f0e6cc", r.box(0.1, 0.1, 2.3, 1.22))
    r.letters("JAKE BRAKE", 1.2, 0.84, 0.24, "#a8322a", thick=0.24, thin=0.16, gap=0.16, serif=True)
    r.fill("#26292d", r.box(0.45, 0.42, 1.35, 0.72) + r.box(1.38, 0.42, 1.72, 0.66) + r.box(1.72, 0.42, 1.88, 0.54))   # a truck
    r.fill("#f0e6cc", r.box(1.52, 0.54, 1.68, 0.63))
    for x in (0.6, 0.78, 1.48, 1.76):
        r.fill("#26292d", r.oval(x, 0.40, 0.075, 0.075))
        r.fill("#f0e6cc", r.oval(x, 0.40, 0.03, 0.03))
    r.letters("LOUD UNTIL TWO", 1.2, 0.17, 0.12, "#26292d", thick=0.22, thin=0.16, gap=0.25, serif=False)
    k["sign"] = r
    r = b.piece(4.0, 2.68, 30, name="cold store")
    r.fill("#8f98a0")
    r.shade(((r.X / 0.12) % 1.0 < 0.3) * 1.0, op.SOOT, 0.4)
    r.light(((r.X / 0.12) % 1.0 > 0.8) * 1.0, "#ffffff", 0.3)
    r.fill("#c5cacc", r.box(2.5, 0.1, 3.5, 2.2))
    r.raised(2.58, 0.2, 3.42, 2.1, 0.03)
    r.fill("#26292d", r.box(2.62, 1.0, 2.70, 1.35))
    r.letters("COLD", 3.05, 1.55, 0.2, "#3a6a8a", thick=0.24, thin=0.18, gap=0.2, serif=False)
    cv.runs(r, 14, 2.68, (0.4, 1.6), op.RUST, 0.35)
    r.shade(r.box(0, 0, 4.0, 0.4) * op.ramp(-r.Y, -0.4, 0.0), op.RUST, 0.6)
    k["cold"] = r
    r = b.piece(0.86, 0.72, 40, name="compressor")
    r.fill("#767f86")
    r.fill("#2b3035", r.oval(0.43, 0.36, 0.28, 0.28))
    for i in range(4):
        a = math.tau * i / 4 + 0.4
        r.fill("#9aa3a9", r.line(0.43, 0.36, 0.43 + 0.24 * math.cos(a), 0.36 + 0.24 * math.sin(a), 0.07))
    k["fan"] = r

    r = b.piece(4.4, 1.04, 34, name="bar front")
    r.fill("#54371f")
    for i in range(6):
        r.raised(0.04 + 0.73 * i, 0.16, 0.72 + 0.73 * i, 0.92, 0.03)
    r.fill("#c4a04a", r.box(0, 0.10, 4.4, 0.13))
    k["bar"] = r
    r = b.piece(3.8, 1.9, 46, name="back bar")
    r.fill("#54371f")
    r.fill("#3f5560", r.box(0.15, 0.82, 3.65, 1.74))
    r.fill("#b9803a", r.box(0.15, 0.82, 3.65, 1.74), 0.45)
    for y in (0.84, 1.28):
        r.fill("#7a5533", r.box(0.15, y - 0.03, 3.65, y + 0.01))
        bottles(r, 0.18, 3.62, y + 0.01, 0.36, 0.095)
    for i in range(4):
        r.raised(0.1 + 0.9 * i, 0.08, 0.96 + 0.9 * i, 0.74, 0.03)
    r.fill("#ffb43a", r.box(0.15, 1.76, 3.65, 1.80))
    k["back"] = r
    r = b.piece(0.92, 1.4, 60, name="jukebox")
    r.fill("#54371f")
    r.fill("#e8a02c", r.box(0.08, 0.1, 0.84, 1.1) + r.oval(0.46, 1.02, 0.38, 0.33))
    r.fill("#a8322a", r.box(0.15, 0.14, 0.77, 1.02) + r.oval(0.46, 1.0, 0.31, 0.26))
    r.fill("#f0e6cc", r.box(0.2, 0.72, 0.72, 1.06))
    for i in range(5):
        r.fill("#6b4526", r.box(0.23, 0.76 + 0.058 * i, 0.44, 0.785 + 0.058 * i) + r.box(0.48, 0.76 + 0.058 * i, 0.69, 0.785 + 0.058 * i))
    for i in range(5):
        r.fill("#e8c07a", r.box(0.2 + 0.11 * i, 0.18, 0.26 + 0.11 * i, 0.6))
    k["juke"] = r
    r = b.piece(1.42, 2.52, 42, name="pool table")
    r.fill("#5f3c20")
    r.fill("#256b42", r.box(0.12, 0.12, 1.30, 2.40))
    r.mottle(0.5, 0.3, 0.06)
    for x in (0.12, 1.30):
        for y in (0.12, 1.26, 2.40):
            r.fill("#15100c", r.oval(x, y, 0.065, 0.065))
    for i, (x, y) in enumerate(((0.5, 0.6), (0.9, 0.9), (0.62, 1.3), (0.95, 1.62), (0.4, 1.8), (0.75, 2.05), (0.7, 0.4))):
        r.fill(("#f4efe2", "#d9a62a", "#a8322a", "#25497c", "#26221f", "#c96a2a", "#5a2a5a")[i], r.oval(x, y, 0.035, 0.035))
    k["table"] = r
    r = b.piece(2.4, 1.5, 40, name="cues and rules")
    cv.boards(r, "#7a5533", 0.2, upright=True)
    for i in range(6):
        x = 0.2 + 0.16 * i
        r.fill("#d9b87a", r.line(x, 0.1, x + 0.01, 1.4, 0.022))
        r.fill("#3a2413", r.line(x, 0.1, x, 0.5, 0.034))
    r.fill("#ece2c8", r.box(1.25, 0.25, 2.3, 1.35))
    for i, w in enumerate(("HOUSE RULES", "ONE  NO", "TWO  SEE ONE")):
        r.letters(w, 1.78, (1.14, 0.86, 0.60)[i], 0.10, "#a8322a" if i == 0 else "#26292d", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["cues"] = r
    r = b.piece(3.0, 1.1, 44, name="number plates")
    r.fill("#a2703e")
    for i in range(7):
        for j in range(4):
            x, y = 0.05 + 0.42 * i, 0.05 + 0.26 * j
            c = ("#e6dcc2", "#d9a62a", "#3a6a8a", "#a8322a", "#4a7a5a")[int(r.rng.integers(5))]
            r.fill(c, r.box(x, y, x + 0.38, y + 0.21))
            ink = "#26292d" if c in ("#e6dcc2", "#d9a62a") else "#f0e6cc"
            r.letters("".join(chr(65 + int(q)) for q in r.rng.integers(0, 26, 2)) + str(int(r.rng.integers(100, 999))), x + 0.19, y + 0.05, 0.10, ink, thick=0.2, thin=0.15, gap=0.15, serif=False)
    k["plates"] = r
    r = b.piece(1.6, 0.74, 30, name="booth table")
    r.fill("#b08a58")
    r.mottle(1.2, 0.1, 0.06)
    for x, y in ((0.4, 0.2), (1.1, 0.5), (0.8, 0.3)):
        r.shade(r.oval(x, y, 0.06, 0.06) * (1 - r.oval(x, y, 0.045, 0.045)), op.STAIN, 0.6)
    r.fill("#d99a3a", r.oval(0.4, 0.5, 0.05, 0.05))
    k["booth"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#6b4526", "bar door", True), ("iron", "#54371f", "yard door", False)):
        r = b.piece(1.0, 2.3, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [D], "timber", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1962), [(X0 + 0.1, X1 - 0.1, 0.0, C1 + 0.02, Z0 + 0.1, Z1 - 0.1), (X1 - 0.15, X2 - 0.1, 0.0, C2 + 0.02, AZ0 + 0.1, AZ1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the floors, the porch, the ramps ---
    b.pad(X0, X1, Z0, Z1, "boards", top=D)
    b.pad(X1, X2, AZ0, AZ1, "boards", top=D)
    b.pad(X0, PX, Z1, ZP, "deck", top=D, edge="timber", sides="sew")
    b.slope([(-1.6, D, ZP), (0.5, D, ZP), (0.5, 0.02, ZP + 1.15), (-1.6, 0.02, ZP + 1.15)], "deck", edge="timber", thick=0.16, edges=(1, 3))
    b.slope([(0.88, D, Z0), (2.62, D, Z0), (2.62, 0.02, Z0 - 1.05), (0.88, 0.02, Z0 - 1.05)], "concrete", edge="kerb", thick=0.16, edges=(1, 3))
    b.skirt(X0, X1, Z0, Z1, "kerb", down=0.44, out=0.0, sides="nw")
    b.rect("e", Z0, AZ0, -0.44, 0.0, X1, "kerb", base=-0.44)
    b.rect("s", PX, X1, -0.44, 0.0, Z1, "kerb", base=-0.44)
    b.skirt(X1, X2, AZ0, AZ1, "kerb", down=0.44, out=0.0)

    # --- the taproom ---
    win = lambda u, w, y0, y1, key: (u, w, y0, y1, k[key], k["in"])
    door, back, arch = (-0.55, 1.5, D, D + 2.3), (1.75, 1.25, D, D + 2.25), (0.15, 3.1, D, D + 2.45)
    low = lambda g: (g[0], g[1], 0.0, g[3])                                    # the wall opens to the ground; the floor makes the sill
    old.wall(b, "x", Z1 - T / 2, X0, X1, HALL, "block", [low(door), win(-4.35, 2.1, 1.12, 2.32, "beer"), win(2.35, 1.55, 1.18, 2.32, "open")], line="lined", out=1, t=T)
    old.wall(b, "z", X0 + T / 2, Z0, Z1, HALL, "block", [win(-0.5, 1.8, 1.95, 2.55, "slit")], line="lined", out=-1, t=T)
    old.wall(b, "x", Z0 + T / 2, X0, X1, HALL, "block", [low(back), win(-0.85, 0.95, 1.85, 2.45, "slit")], line="lined", out=-1, t=T)
    old.wall(b, "z", X1 - T / 2, Z0, AZ0, HALL, "block", line="lined", out=1, t=T)
    old.wall(b, "z", X1 - T / 2, AZ0, Z1, C1, "lined", [low(arch)], line="lined", out=-1, t=T, line_top=C2)
    b.rect("e", AZ0, Z1, 3.0, HALL, X1, "block")
    for s in (1, -1):
        b.casing("z", X1 - T / 2, arch, s, "oak", t=T)
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, C1, "plaster")
    old.door(b, "x", Z1 - T / 2, 1, door, m, t=T, hinge=-1)
    old.door(b, "x", Z0 + T / 2, -1, back, m, leaf="iron", t=T)

    xa, xb, zs, zn = X0 - 0.24, X1 + 0.24, RZ + HZ, RZ - HZ
    st = dict(under="timber", edge="steel", thick=0.13)
    b.slope([(xa, EY, zs), (xb, EY, zs), (xb, RY, RZ), (xa, RY, RZ)], "tin", edges=(0, 1, 3), **st)
    b.slope([(xb, EY, zn), (xa, EY, zn), (xa, RY, RZ), (xb, RY, RZ)], "tin", edges=(0, 1, 3), **st)
    for x, s in ((X0, -1), (X1, 1)):
        b.poly([(x, HALL, Z0), (x, HALL, Z1), (x, RY - 0.12, RZ)], "pine", look=(s, 0, 0))
    b.turned(-3.6, -2.1, [(4.4, 0.16), (5.98, 0.16), (5.98, 0.28), (6.1, 0.2)], ("iron", "steel", "steel"), n=6)

    # --- the pool room ---
    top = [(X1, lean(X1) - 0.13), (X2, lean(X2) - 0.13)]
    old.wall(b, "x", AZ1 - TA / 2, X1, X2, top, "pine", [win(6.25, 1.85, 1.12, 2.28, "pool")], line="lined", out=1, t=TA)
    old.wall(b, "x", AZ0 + TA / 2, X1, X2, top, "pine", line="lined", out=-1, t=TA)
    old.wall(b, "z", X2 - TA / 2, AZ0, AZ1, lean(X2) - 0.13, "pine", [win(0.2, 1.65, 1.2, 2.28, "open")], line="lined", out=1, t=TA)
    old.wall(b, "z", X1 + TA / 2, Z1, AZ1, lean(X1) - 0.13, "pine", line="lined", out=-1, t=TA)
    b.rect("n", X1, X1 + TA, D, C2, Z1, "lined")
    b.rect("d", X1, X2 - TA, AZ0 + TA, AZ1 - TA, C2, "plaster")
    b.slope([(X1, lean(X1), AZ1 + 0.26), (X2 + 0.28, lean(X2 + 0.28), AZ1 + 0.26), (X2 + 0.28, lean(X2 + 0.28), AZ0 - 0.22), (X1, lean(X1), AZ0 - 0.22)], "tin", under="timber", edge="steel", thick=0.13, edges=(0, 1, 2, 3))

    # --- the porch roof, its posts and rails, the bench ---
    b.slope([(xa, 2.9, ZP + 0.22), (2.82, 2.9, ZP + 0.22), (2.82, 3.3, Z1), (xa, 3.3, Z1)], "rust", under="timber", edge="timber", thick=0.14, edges=(0, 1, 3))
    b.block((-1.95, 3.14, ZP + 0.26), (5.4, 0.62, 0.1), "oak", pics={"s": k["fascia"]}, sides="nsewud")
    for x in (-6.55, -1.75, 0.65, 2.52):
        b.block((x, D + 1.33, ZP - 0.14), (0.16, 2.66, 0.16), "timber", solid=True, sides="nsew")
    for x, w in ((-4.15, 4.66), (1.58, 1.72)):
        b.block((x, D + 0.92, ZP - 0.14), (w, 0.09, 0.1), "timber", sides="nsud")
        b.block((x, D + 0.48, ZP - 0.14), (w, 0.07, 0.06), "timber", sides="nsud")
        b.hit((x, D + 0.5, ZP - 0.14), (w, 1.0, 0.1))
    b.block((X0 + 0.14, D + 0.92, 4.89), (0.1, 0.09, 2.1), "timber", sides="ewud")
    b.block((X0 + 0.14, D + 0.48, 4.89), (0.06, 0.07, 2.1), "timber", sides="ewud")
    b.hit((X0 + 0.14, D + 0.5, 4.89), (0.1, 1.0, 2.1))
    b.block((-3.9, D + 0.42, Z1 + 0.42), (2.1, 0.07, 0.46), "timber", solid=True, sides="nsewud")
    for x in (-4.75, -3.05):
        b.block((x, D + 0.2, Z1 + 0.42), (0.1, 0.38, 0.4), "timber", solid=True, sides="nsew")
    b.block((-0.55, D + 2.66, Z1 + 0.1), (0.2, 0.16, 0.2), "lamp", sides="sewd")
    b.slope([(0.91, D + 2.4, Z0 - 0.82), (2.59, D + 2.4, Z0 - 0.82), (2.59, D + 2.6, Z0), (0.91, D + 2.6, Z0)], "rust", under="timber", edge="timber", thick=0.08, edges=(0, 1, 3))

    # --- the road sign and the horns ---
    sx, sz = 3.62, ZP + 0.52
    for q in (-0.88, 0.88):
        b.block((sx + q, 1.63, sz), (0.2, 4.14, 0.2), "timber", solid=True, sides="nsew")
    b.block((sx, 4.35, sz), (2.4, 1.32, 0.3), "red", solid=True, pics={"s": k["sign"], "n": k["sign"]}, sides="nsewd")
    b.block((sx, 5.06, sz), (2.52, 0.1, 0.4), "chrome", sides="nsewud")
    sq = lambda x, y, z, r: [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)]
    for q, l in ((-0.42, 0.96), (0.38, 0.8)):
        b.block((sx + q, 5.17, sz - 0.15), (0.1, 0.14, 0.12), "iron", sides="nsew")
        b.loft(sq(sx + q, 5.28, sz - 0.34, 0.045), sq(sx + q, 5.32, sz + l - 0.4, 0.07), "chrome")
        b.loft(sq(sx + q, 5.32, sz + l - 0.4, 0.07), sq(sx + q, 5.34, sz + l - 0.24, 0.16), "chrome")

    # --- the cold store, the barrels ---
    b.block((-4.6, 1.34, -6.15), (4.0, 2.68, 1.9), "ribbed", solid=True, pics={"n": k["cold"]}, sides="new")
    b.slope([(-6.72, 2.76, -7.24), (-2.48, 2.76, -7.24), (-2.48, 2.96, Z0), (-6.72, 2.96, Z0)], "rust", under="timber", edge="steel", thick=0.12, edges=(0, 1, 3))
    b.block((-5.3, 1.75, -7.32), (0.86, 0.72, 0.44), "steel", solid=True, pics={"n": k["fan"]}, sides="newud")
    b.block((-1.8, 0.07, -5.85), (1.2, 0.14, 0.9), "timber", solid=True, sides="nsewu")
    for x, y in ((-2.1, 0.14), (-1.52, 0.14), (-1.81, 0.72)):
        b.turned(x, -5.85, [(y, 0.24), (y + 0.29, 0.255), (y + 0.57, 0.24)], "chrome", n=8, solid=0.8)

    # --- the bar ---
    b.block((-3.6, D + 0.52, -1.65), (4.4, 1.04, 0.72), "oak", solid=True, pics={"s": k["bar"], "n": k["bar"]}, sides="nsew")
    b.block((-3.6, D + 1.07, -1.65), (4.52, 0.06, 0.84), "timber", sides="nsewud")
    b.block((-3.4, D + 1.27, -1.65), (0.38, 0.34, 0.2), "chrome", solid=True, sides="nsewu")
    b.block((-3.8, D + 0.95, -4.72), (3.8, 1.9, 0.44), "oak", solid=True, pics={"s": k["back"]}, sides="sewu")
    for i in range(5):
        x = -5.2 + i * 0.82
        b.turned(x, -0.78, [(D + 0.68, 0.17), (D + 0.77, 0.19)], "vinyl", n=7)
        b.block((x, D + 0.34, -0.78), (0.08, 0.68, 0.08), "chrome", sides="nsew")
        b.hit((x, D + 0.38, -0.78), (0.2, 0.76, 0.2))
    b.block((-0.15, D + 0.7, -4.66), (0.92, 1.4, 0.56), "oak", solid=True, pics={"s": k["juke"]}, sides="sewu")
    b.block((-4.55, D + 0.74, 2.15), (1.6, 0.06, 0.74), "timber", solid=True, pics={"u": k["booth"]}, sides="nsewud")
    b.block((-4.55, D + 0.36, 2.15), (0.8, 0.7, 0.08), "iron", solid=True, sides="nsew")
    for s in (-1, 1):
        b.block((-4.55, D + 0.23, 2.15 + s * 0.8), (1.6, 0.46, 0.48), "vinyl", solid=True)
        b.block((-4.55, D + 0.75, 2.15 + s * 0.98), (1.6, 0.58, 0.14), "vinyl", solid=True)
    b.show("w", -4.6, -1.8, D + 1.25, D + 2.3, X1 - T - 0.04, k["plates"])
    b.show("s", 5.0, 7.4, D + 0.55, D + 2.05, AZ0 + TA + 0.04, k["cues"])
    b.block((6.25, D + 0.78, 0.2), (1.42, 0.2, 2.52), "oak", solid=True, pics={"u": k["table"]}, sides="nsewud")
    for x in (5.72, 6.78):
        for z in (-0.86, 1.26):
            b.block((x, D + 0.34, z), (0.14, 0.68, 0.14), "oak", solid=True, sides="nsew")
    rc = lambda y, w, l: [(6.25 - w, y, 0.2 - l), (6.25 + w, y, 0.2 - l), (6.25 + w, y, 0.2 + l), (6.25 - w, y, 0.2 + l)]
    lo, hi = rc(2.24, 0.28, 0.68), rc(2.46, 0.12, 0.48)
    for i, v in enumerate(((0, 0.5, -1), (1, 0.5, 0), (0, 0.5, 1), (-1, 0.5, 0))):
        b.poly([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], "shade", look=v)
    b.poly(hi, "shade", look=(0, 1, 0))
    b.poly(lo, "lamp", look=(0, -1, 0))
    b.block((6.25, 2.6, 0.2), (0.03, 0.28, 0.03), "iron", sides="nsew")
    for x, z in ((-3.6, 0.6), (1.6, -0.4)):
        b.block((x, C1 - 0.05, z), (1.6, 0.1, 0.26), "lamp", sides="nsewd")

    notes = ("Oxgate's bar on the south highway, 1962: 15.1 x 14.5 m, a taproom with its ridge at 5.0 m, a porch, a pool room and a cold "
             "store. Floors and porch 0.16 m up, with a ramp at each door; the front door 1.50 x 2.30 m, the yard door 1.25 x 2.25 m, an "
             "archway of 3.10 m to the pool table. One image, 1024 across, painted by the script; the block is the role `wall`, for the "
             "game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, HALL, Z0, Z1, "nswe", proud=0.15, deep=0.3)
        for v, z in ((1, zs), (-1, zn)):
            f.poly([(xa, EY, z), (xb, EY, z), (xb, RY, RZ), (xa, RY, RZ)], (0, 1, v), proud=0.1, deep=0.1)
        for x, s in ((X0, -1), (X1, 1)):
            f.poly([(x, HALL, Z0), (x, HALL, Z1), (x, RY - 0.05, RZ)], (s, 0, 0), proud=0.15, deep=0.2)
        f.box(X1, X2, 0, lean(X2) - 0.13, AZ0, AZ1, "nse", proud=0.15, deep=0.3)
        f.poly([(X1, 0, Z1), (X1, 0, AZ1), (X1, lean(X2) - 0.13, AZ1), (X1, lean(X2) - 0.13, Z1)], (-1, 0, 0), proud=0.15, deep=0.3)
        for z, s in ((AZ1, 1), (AZ0, -1)):
            f.poly([(X1, lean(X2) - 0.13, z), (X2, lean(X2) - 0.13, z), (X1, lean(X1), z)], (0, 0, s), proud=0.3, deep=0.3)
        a = lambda y0, y1: [(X1, y0, AZ1 + 0.26), (X2 + 0.28, y1, AZ1 + 0.26), (X2 + 0.28, y1, AZ0 - 0.22), (X1, y0, AZ0 - 0.22)]
        f.poly(a(lean(X1), lean(X2 + 0.28)), (0, 1, 0), proud=0.1, deep=0.1)
        for v in (1, -1):
            f.poly([(xa, 2.85, ZP + 0.24), (2.82, 2.85, ZP + 0.24), (2.82, 3.3, Z1), (xa, 3.3, Z1)], (0, v, 0), proud=0.12, deep=0.12)
            f.poly([(-4.65, 2.84, ZP + 0.27), (0.75, 2.84, ZP + 0.27), (0.75, 3.45, ZP + 0.27), (-4.65, 3.45, ZP + 0.27)], (0, 0, v), proud=0.1, deep=0.1)
        f.box(X0, PX, 0, D, Z1, ZP, "sewu", proud=0.1, deep=0.1)
        for x in (-6.55, -1.75, 0.65, 2.52):
            f.poly([(x - 0.1, D, ZP - 0.1), (x + 0.1, D, ZP - 0.1), (x + 0.1, 2.85, ZP - 0.1), (x - 0.1, 2.85, ZP - 0.1)], (0, 0, 1), proud=0.1, deep=0.1)
        f.box(sx - 1.2, sx + 1.2, 3.69, 5.11, sz - 0.15, sz + 0.15, "nsewud", proud=0.05, deep=0.05)
        for q in (-0.88, 0.88):
            for v in (1, -1):
                f.poly([(sx + q - 0.1, 0, sz), (sx + q + 0.1, 0, sz), (sx + q + 0.1, 3.69, sz), (sx + q - 0.1, 3.69, sz)], (0, 0, v), proud=0.12, deep=0.12)
        f.box(-6.6, -2.6, 0, 2.7, -7.1, Z0, "new", proud=0.1, deep=0.1)
        f.poly([(-6.72, 2.76, -7.24), (-2.48, 2.76, -7.24), (-2.48, 2.96, Z0), (-6.72, 2.96, Z0)], (0, 1, 0), proud=0.1, deep=0.1)
    b.finish(notes, tints={"wall": "#9aa892"}, shots=(("front", 28, 13, 0.85), ("back", 215, 16, 0.85)), middle=(0.0, 2.4, 0.5), far=far,
             eyes=((-1.0, 1.7, 17.0, 3), (12.0, 1.7, 14.0, 325), (-0.4, 1.86, 3.0, 325), (1.5, 1.86, 1.5, 285), (3.2, 1.86, 2.4, 110), (-1.5, 1.86, -3.8, 130), (1.0, 1.7, -15.0, 190), (-5.0, 1.86, 5.2, 90)))


if __name__ == "__main__":
    build()
