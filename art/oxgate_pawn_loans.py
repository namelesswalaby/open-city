"""Oxgate: the highway pawnshop, painted (`oxgate_pawn_loans`).

    python3 art/build.py oxgate_pawn_loans

The Other Hand, 1991: a pale block hall with a tall blue billboard front, a lower loan wing set back beside it, and a
windowless concrete vault behind that. One door, one camera, three brass balls on the corner. Inside: a showcase, a
barred counter with a way round its west end, and the vault with its safe.

Walls, billboard, awning, brass balls, camera, counter and safe are shapes. Bars, glass, what is in the window, the
wall of pledges, the caged roof machine and lettering are paint.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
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

NAME = "oxgate_pawn_loans"
XW, XM, XE, XV = -6.1, 0.85, 5.3, 6.15                                    # west wall, the step, the loan wing's end, the vault's
ZN, ZV, ZE, ZS, T = -7.6, -2.4, 6.2, 7.4, 0.3                             # rear, the vault's front, the wing's front, the hall's front
ROOF, RIM, ROOF2, RIM2, VTOP = 4.35, 4.54, 4.05, 4.22, 3.78               # hall roof and its edge, wing roof and its edge, vault top
C1, C2, C3 = 4.13, 3.74, 3.53

PLAIN = {
    "blue": "#25497c", "gold": "#d6a12c", "brass": "#e0ad32", "cream": "#d5cdb8", "steel": "#7b838b", "iron": "#262a2f", "white": "#e4e7e9", "plaster": "#e6e1d5", "lamp": "#fff0ba", "reveal": "#8d8672",
    "frame": "#262a2f", "oak": "#5f432b", "kerb": "#8b877e",
}


def guitar(r, x, y, h, c):
    """A guitar hung by its neck, y its foot."""
    r.fill("#3a2a1c", r.box(x - 0.025, y + 0.4 * h, x + 0.025, y + 0.95 * h) + r.box(x - 0.045, y + 0.88 * h, x + 0.045, y + h))
    r.fill(c, r.oval(x, y + 0.16 * h, 0.19 * h, 0.16 * h) + r.oval(x, y + 0.38 * h, 0.14 * h, 0.12 * h))
    r.fill("#1f1712", r.oval(x, y + 0.30 * h, 0.05 * h, 0.05 * h))
    r.light(r.oval(x - 0.08 * h, y + 0.2 * h, 0.03 * h, 0.08 * h), "#ffffff", 0.35)
    r.fill("#e4dcc6", r.box(x - 0.006, y + 0.14 * h, x + 0.006, y + 0.9 * h))


def tag(r, x, y):
    r.fill("#f2e6c0", r.box(x, y, x + 0.07, y + 0.05))
    r.fill("#a8382c", r.box(x + 0.012, y + 0.018, x + 0.055, y + 0.03))


def pledge(r, i, x, y):
    """One of the things people leave behind, about 0.45 m across, its middle at x, its foot at y."""
    k = i % 8
    if k == 0:
        r.fill("#d9a62a", r.box(x - 0.18, y + 0.12, x + 0.1, y + 0.26) + r.box(x - 0.02, y, x + 0.08, y + 0.2))
        r.fill("#33383c", r.box(x + 0.1, y + 0.17, x + 0.24, y + 0.20) + r.box(x - 0.06, y - 0.02, x + 0.1, y + 0.04))
    elif k == 1:
        r.fill("#2c3034", r.box(x - 0.24, y, x + 0.24, y + 0.32))
        r.fill("#5f7f8c", r.box(x - 0.19, y + 0.05, x + 0.12, y + 0.27))
    elif k == 2:
        r.fill("#c9a24a", r.oval(x, y + 0.2, 0.2, 0.2))
        r.fill("#f2ead6", r.oval(x, y + 0.2, 0.16, 0.16))
        r.fill("#26221f", r.line(x, y + 0.2, x, y + 0.31, 0.018) + r.line(x, y + 0.2, x + 0.08, y + 0.16, 0.018))
    elif k == 3:
        r.fill("#b98a2c", r.poly([(x - 0.25, y + 0.12), (x + 0.12, y + 0.17), (x + 0.26, y + 0.30), (x + 0.26, y + 0.02), (x + 0.12, y + 0.13), (x - 0.25, y + 0.08)]))
        r.fill("#8a641c", r.line(x - 0.1, y + 0.1, x - 0.1, y + 0.24, 0.02) + r.line(x, y + 0.1, x, y + 0.24, 0.02))
    elif k == 4:
        r.fill("#7a8a94", r.oval(x, y + 0.17, 0.17, 0.17))
        r.fill("#2c3034", r.oval(x, y + 0.17, 0.10, 0.10) + r.box(x - 0.24, y, x + 0.24, y + 0.03))
    elif k == 5:
        r.fill("#8c3f30", r.box(x - 0.22, y, x + 0.22, y + 0.3))
        r.fill("#e4dcc6", r.box(x - 0.17, y + 0.12, x + 0.17, y + 0.25))
        r.fill("#33383c", r.oval(x - 0.08, y + 0.185, 0.04, 0.04) + r.oval(x + 0.08, y + 0.185, 0.04, 0.04))
    elif k == 6:
        r.fill("#e4dcc6", r.oval(x, y + 0.19, 0.16, 0.19))
        r.fill("#3a2a1c", r.oval(x - 0.06, y + 0.21, 0.035, 0.045) + r.oval(x + 0.06, y + 0.21, 0.035, 0.045) + r.box(x - 0.07, y + 0.05, x + 0.07, y + 0.08))
    else:
        r.fill("#4a6a4a", r.box(x - 0.2, y + 0.04, x + 0.2, y + 0.24) + r.box(x - 0.09, y + 0.24, x + 0.09, y + 0.28))
    tag(r, x + 0.1, y - 0.01)


def goods(r, x0, y0, x1, y1):
    """The window: guitars hung up, small things on two shelves, and a blind of price cards behind."""
    r.fill("#5a4a34", r.box(x0, y0, x1, y1), 0.55)
    for j, y in enumerate((y0 + 0.02, y0 + 0.5)):
        r.fill("#c8a060", r.box(x0, y - 0.02, x1, y + 0.02))
        for i, x in enumerate(np.arange(x0 + 0.3, x1 - 0.2, 0.52)):
            pledge(r, i * 3 + j * 5 + 1, x, y + 0.03)
    for i, x in enumerate(np.arange(x0 + 0.32, x1 - 0.1, 0.48)):
        guitar(r, x, y0 + 0.92, 0.66, ("#b82d28", "#d4882a", "#3a5a7a", "#7a3a24")[i % 4])


def desk(r, x0, y0, x1, y1):
    """The loan window: a desk, a lamp, a chair with nobody in it, a great many filing drawers."""
    for i in range(6):
        for j in range(4):
            a, y = x0 + 0.06 + 0.36 * i, y0 + 0.12 + 0.26 * j
            r.fill("#6f7a70", r.box(a, y, a + 0.33, y + 0.23))
            r.fill("#e9dfc0", r.box(a + 0.1, y + 0.12, a + 0.23, y + 0.17))
    r.fill("#5f432b", r.box(x0, y0, x1, y0 + 0.22))
    r.fill("#7a3a2c", r.box(x0 + 1.1, y0 + 0.1, x0 + 1.55, y0 + 0.75))
    cv.lamp_in(r, x0 + 0.6, y1 - 0.35, y1)


def bars(r, x0, y0, x1, y1, step=0.22, rail=(0.5,)):
    for x in np.arange(x0 + step / 2, x1, step):
        r.shade(r.box(x + 0.02, y0, x + 0.05, y1), op.NIGHT, 0.4)
        r.fill("#262a2f", r.box(x - 0.018, y0, x + 0.018, y1))
        r.light(r.box(x - 0.018, y0, x - 0.006, y1), "#ffffff", 0.3)
    for v in rail:
        y = y0 + (y1 - y0) * v
        r.fill("#262a2f", r.box(x0, y - 0.025, x1, y + 0.025))


def paint(b):
    k = {}

    def pale(r):
        r.blocks("#dcd7ca", 0.4, 0.2, 0.012, np.array(op.rgb("#b5b0a2"), np.float32), vary=0.04, offset=0.5)
        r.mottle(1.6, 1.0, 0.07)
        cv.runs(r, 24, r.mh, (0.4, 2.0), "#7d776a", 0.35)

    def base(r):
        r.blocks("#4a4e54", 0.4, 0.2, 0.012, np.array(op.rgb("#35393e"), np.float32), vary=0.05, offset=0.5)
        r.shade(r.box(0, 0, r.mw, 0.35) * op.ramp(-r.Y, -0.35, 0.0), op.STAIN, 0.6)
    cv.strips(b, 28, {
        "block": (4.6, 28, pale, "wall", "zero"), "base": (0.8, 30, base, "painted", "zero"), "vault": (3.8, 24, lambda r: cv.concrete(r, "#8c8b84", boarded=0.3), "painted", "zero"),
        "lined": (4.2, 24, lambda r: cv.lined(r, "#4a617c", "#e2d9c2", 1.1, matchboard=False, rail="#262a2f", top=None, skirting="#262a2f")),
        "floor": (2.4, 26, lambda r: (cv.tiles(r, "#b9b2a0", "#8f988f", 0.4), r.shade(r.noise(0.8, 0.9) ** 2, op.STAIN, 0.25))),
        "concrete": (1.5, 26, lambda r: cv.ground(r, "#98948b", joint=1.5)), "roof": (2.0, 22, lambda r: cv.felt(r, "#4a4b4e"))})
    b.paints["floor"].slide = 0.0

    w = cv.shop_window(b, 3.5, 1.66, goods, "#262a2f", 2, px=48, trim="#25497c", sill=0.12, head=0.12, sides=0.09, name="pledge window", seed=0.3, warm="#a08048", dark="#4a3a26")
    bars(w.region, 0.09, 0.12, 3.59, 1.78)
    w2 = cv.shop_window(b, 2.2, 1.3, desk, "#262a2f", 2, px=44, trim="#25497c", sill=0.12, head=0.08, sides=0.08, name="loan window", seed=1.3, warm="#a99a6c", dark="#4a4a3c")
    bars(w2.region, 0.08, 0.12, 2.28, 1.42)
    inn = inner_window(b, 2.6, 1.5, 3, 1, frame="#262a2f", wall="#e2d9c2", px=26, meet=None, seed=1.0, land="#8d8878", name="window inside")
    bars(inn.region, inn.margin[0], inn.margin[1], inn.margin[0] + 2.6, inn.margin[1] + 1.5)
    k["w"], k["w2"], k["inn"] = w, w2, inn
    r = b.piece(1.6, 0.6, 44, name="glass blocks")
    r.fill("#8d8672")
    for i in range(8):
        for j in range(3):
            a, y = 0.02 + 0.196 * i, 0.02 + 0.19 * j
            r.fill("#6f8f98", r.box(a, y, a + 0.18, y + 0.17))
            r.light(r.box(a + 0.02, y + 0.09, a + 0.09, y + 0.15), "#ffffff", 0.45)
            r.shade(r.box(a, y, a + 0.18, y + 0.03), op.NIGHT, 0.4)
    bars(r, 0, 0, 1.6, 0.6, 0.32, ())
    k["slit"] = cv.Picture(r, 1.6, 0.6)

    r = b.piece(5.8, 0.98, 54, name="billboard")
    cv.signboard(r, "THE OTHER HAND", "#f2eee2", "#25497c", edge="#d6a12c", second="PAWN AND LOANS    WE HOLD ON TO THINGS", serif=True)
    k["sign"] = r
    r = b.piece(3.6, 0.48, 50, name="loans sign")
    cv.signboard(r, "LOANS ON ANYTHING", "#f2eee2", "#a8382c", edge="#25497c", serif=False)
    k["loans"] = r
    r = b.piece(5.2, 1.9, 40, name="wall of pledges")
    r.fill("#b08a58")
    f = ((r.X % 0.08 < 0.02) & (r.Y % 0.08 < 0.02))
    r.shade(f * 1.0, op.SOOT, 0.55)
    for i, x in enumerate((0.3, 0.78, 1.26, 4.0, 4.45, 4.9)):
        guitar(r, x, 0.85, 0.95, ("#b82d28", "#d4882a", "#e4dcc6", "#3a5a7a", "#7a3a24", "#c9a24a")[i])
        tag(r, x + 0.03, 0.84)
    for i in range(10):
        pledge(r, i * 3 + 2, 0.32 + 0.5 * i, 0.12)
    for i in range(4):
        pledge(r, i * 5 + 3, 1.9 + 0.5 * i, 0.68)
        pledge(r, i * 5 + 6, 1.9 + 0.5 * i, 1.25)
    k["wall"] = r
    r = b.piece(5.6, 2.1, 34, name="unclaimed shelves")
    r.fill("#4a4e54")
    for j in range(4):
        y = 0.06 + 0.5 * j
        r.fill("#7b838b", r.box(0, y - 0.04, 5.6, y))
        for i in range(10):
            if r.rng.random() < 0.88:
                x = 0.32 + 0.55 * i
                if r.rng.random() < 0.35:
                    h = r.rng.uniform(0.2, 0.38)
                    r.fill("#a98656", r.box(x - 0.24, y, x + 0.22, y + h))
                    r.fill("#cdb084", r.box(x - 0.03, y, x + 0.02, y + h))
                    tag(r, x + 0.08, y + 0.06)
                else:
                    pledge(r, int(r.rng.integers(8)), x, y + 0.01)
    k["back"] = r
    r = b.piece(3.6, 1.08, 40, name="showcase")
    r.fill("#5f432b")
    for i in range(4):
        r.raised(0.05 + 0.88 * i, 0.08, 0.89 + 0.88 * i, 0.55, 0.025)
    r.fill("#1f2a3a", r.box(0.04, 0.64, 3.56, 1.04))
    for y in (0.66, 0.85):
        r.fill("#c5ccd0", r.box(0.04, y, 3.56, y + 0.012))
        for x in np.arange(0.12, 3.5, 0.13):
            c = ("#e8c050", "#d9dee2", "#e8c050", "#c04a3a")[int(r.rng.integers(4))]
            r.fill(c, r.oval(x, y + 0.075, 0.035, 0.045))
            r.fill("#f2ead6" if r.rng.random() < 0.5 else "#1f2a3a", r.oval(x, y + 0.075, 0.02, 0.026))
    r.light(r.poly([(0.6, 0.64), (0.9, 0.64), (1.2, 1.04), (0.9, 1.04)]) + r.poly([(2.4, 0.64), (2.5, 0.64), (2.8, 1.04), (2.7, 1.04)]), "#ffffff", 0.35)
    k["case"] = r
    r = b.piece(3.6, 0.86, 34, name="showcase top")
    r.fill("#1f2a3a")
    for i in range(9):
        a = 0.08 + 0.39 * i
        r.fill(("#7a2a34", "#25497c", "#3a3a3e")[i % 3], r.box(a, 0.1, a + 0.33, 0.76))
        for j in range(3):
            for q in range(3):
                r.fill(("#e8c050", "#d9dee2")[(i + q) % 2], r.oval(a + 0.07 + 0.095 * q, 0.22 + 0.2 * j, 0.025, 0.035))
    r.light(r.poly([(0.4, 0), (0.9, 0), (1.5, 0.86), (1.0, 0.86)]), "#ffffff", 0.25)
    r.fill("#c5ccd0", r.box(0, 0, 3.6, 0.03) + r.box(0, 0.83, 3.6, 0.86))
    k["case_top"] = r
    r = b.piece(3.78, 1.04, 32, name="loan counter")
    r.fill("#5f432b")
    for i in range(4):
        r.raised(0.05 + 0.93 * i, 0.12, 0.93 + 0.93 * i, 0.94, 0.03)
    k["counter"] = r
    r = b.piece(1.55, 2.16, 48, name="safe")
    r.fill("#3a4a44")
    r.raised(0.08, 0.1, 1.47, 2.06, 0.04)
    r.fill("#d6a12c", r.box(0.16, 0.18, 1.39, 0.20) + r.box(0.16, 1.96, 1.39, 1.98) + r.box(0.16, 0.18, 0.18, 1.98) + r.box(1.37, 0.18, 1.39, 1.98))
    r.letters("NOT YOURS", 0.775, 1.62, 0.15, "#d6a12c", thick=0.22, thin=0.14, gap=0.22, serif=True)
    r.letters("YET", 0.775, 1.42, 0.12, "#d6a12c", thick=0.22, thin=0.14, gap=0.22, serif=True)
    r.fill("#d9dee2", r.oval(0.55, 1.05, 0.14, 0.14))
    r.fill("#26221f", r.oval(0.55, 1.05, 0.10, 0.10))
    for i in range(5):
        a = math.tau * i / 5
        r.fill("#e0ad32", r.line(1.02, 1.05, 1.02 + 0.2 * math.cos(a), 1.05 + 0.2 * math.sin(a), 0.035))
    r.fill("#e0ad32", r.oval(1.02, 1.05, 0.06, 0.06))
    k["safe"] = r
    r = b.piece(1.9, 1.14, 34, name="caged roof machine")
    r.fill("#33373b")
    r.fill("#8b9399", r.box(0.25, 0, 1.65, 0.86))
    for y in np.arange(0.12, 0.76, 0.08):
        r.fill("#4a5056", r.box(0.35, y, 1.55, y + 0.04))
    bars(r, 0, 0, 1.9, 1.14, 0.19, (0.03, 0.5, 0.97))
    k["cage"] = r
    r = b.piece(0.52, 0.68, 44, name="meter")
    r.fill("#7b838b")
    r.fill("#dfe5e2", r.oval(0.26, 0.42, 0.15, 0.15))
    r.fill("#a8382c", r.box(0.1, 0.08, 0.42, 0.18))
    k["meter"] = r

    b.doors = {}
    r = b.piece(1.0, 2.3, 40, name="security door")
    cv.panel_door(r, "#343a40", glass=False)
    bars(r, 0.16, 1.2, 0.84, 2.1, 0.17, ())
    b.doors["door"] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "iron", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1991), [(XW + 0.1, XM, 0.0, C1 + 0.02, ZN + 0.1, ZS - 0.1), (0.5, XE - 0.1, 0.0, C2 + 0.02, ZV + 0.05, ZE - 0.1), (0.6, XV - 0.1, 0.0, C3 + 0.02, ZN + 0.1, ZV + 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- the ground ---
    b.pad(XW, XM, ZN, ZS, "floor")
    b.pad(XM, XE, ZV, ZE, "floor")
    b.pad(XM, XV, ZN, ZV, "concrete")
    b.pad(-1.45, 1.05, ZS, ZS + 1.33, "concrete", edge="kerb")
    b.skirt(XW, XM, ZN, ZS, "kerb", down=0.44, out=0.0, sides="nsw")
    b.rect("e", ZE, ZS, -0.44, 0.0, XM, "kerb", base=-0.44)
    b.skirt(XM, XE, ZV, ZE, "kerb", down=0.44, out=0.0, sides="se")
    b.skirt(XM, XV, ZN, ZV + 0.3, "kerb", down=0.44, out=0.0, sides="nse")

    # --- the walls ---
    slit = lambda u, w: (u, w, 2.2, 2.8, k["slit"], k["slit"])
    door = (-0.2, 1.45, 0.0, 2.3)
    old.wall(b, "x", ZS - T / 2, XW, XM, RIM, "block", [door, (-3.35, 3.5, 0.82, 2.48, k["w"], k["inn"])], line="lined", out=1, t=T, line_top=C1)
    old.wall(b, "z", XW + T / 2, ZN, ZS, RIM, "block", [slit(1.6, 1.6)], line="lined", out=-1, t=T, line_top=C1)
    old.wall(b, "x", ZN + T / 2, XW, XM, RIM, "block", line="lined", out=-1, t=T, line_top=C1)
    old.wall(b, "z", XM - T / 2, ZE - T, ZS, RIM, "block", line="lined", out=1, t=T, line_top=C1)
    b.rect("n", XM - T, XM, 0.04, C1, ZE - T, "lined")
    old.wall(b, "x", ZE - T / 2, XM, XE, RIM2, "block", [(3.08, 2.2, 1.04, 2.34, k["w2"], k["inn"])], line="lined", out=1, t=T, line_top=C2)
    old.wall(b, "z", XE - T / 2, ZV, ZE, RIM2, "block", [slit(2.2, 1.4)], line="lined", out=1, t=T, line_top=C2)
    old.wall(b, "z", XV - T / 2, ZN, ZV + 0.3, VTOP, "vault", line="vault", out=1, t=T, line_top=C3)
    old.wall(b, "x", ZN + T / 2, XM, XV, VTOP, "vault", line="vault", out=-1, t=T, line_top=C3)
    b.rect("s", XE, XV, 0.0, VTOP, ZV + 0.3, "vault")
    b.hit(((XE + XV) / 2, VTOP / 2, ZV + 0.15), (XV - XE, VTOP, T))
    old.wall(b, "x", ZV, XM, XV - T, C2, "lined", [(1.95, 1.35, 0.0, 2.3)], line="vault", out=1, t=0.26)
    b.casing("x", ZV, (1.95, 1.35, 0.0, 2.3), 1, "iron", t=0.26)
    old.wall(b, "z", XM - 0.13, ZN + T, ZV + 0.13, C3, "vault", out=1, t=0.26)
    b.rect("w", ZN + T, ZV + 0.13, 0.04, C1, XM - 0.26, "lined")
    b.rect("s", XM - 0.26, XM, 0.04, C1, ZV + 0.13, "lined")
    b.rect("e", ZV + 0.3, ZE, ROOF2, RIM, XM, "block")
    b.rect("e", ZN, ZV + 0.3, VTOP, RIM, XM, "block")
    b.rect("n", XM, XE, VTOP, RIM2, ZV, "block")
    b.hit((XM - 0.14, 4.2, -0.7), (0.28, 0.7, 13.8))
    for way, a, c, at in (("s", XW, -0.98, ZS + 0.04), ("s", 0.6, XM, ZS + 0.04), ("e", ZE, ZS, XM + 0.04), ("s", XM, XE, ZE + 0.04), ("w", ZN, ZS, XW - 0.04), ("e", ZV + 0.3, ZE, XE + 0.04)):
        b.rect(way, a, c, 0.0, 0.8, at, "base")
    old.door(b, "x", ZS - T / 2, 1, door, m, t=T, light=False)
    b.rect("d", XW + T, XM, ZN + T, ZS - T, C1, "plaster")
    b.rect("d", XM, XE - T, ZV + 0.13, ZE - T, C2, "plaster")
    b.rect("w", ZV + 0.13, ZE - T, C2, C1, XM, "plaster")
    b.rect("d", XM, XV - T, ZN + T, ZV - 0.13, C3, "vault")

    # --- the roofs and their edges ---
    b.rect("u", XW + T, XM - T, ZN + T, ZS - 0.32, ROOF, "roof")
    b.rect("u", XM, XE - T, ZV + 0.3, ZE - T, ROOF2, "roof")
    b.rect("u", XM, XV, ZN, ZV + 0.3, VTOP, "roof")
    b.hit(((XW + XM) / 2, ROOF - 0.1, (ZN + ZS) / 2), (XM - XW, 0.2, ZS - ZN))
    b.hit(((XM + XE) / 2, ROOF2 - 0.1, (ZV + ZE) / 2), (XE - XM, 0.2, ZE - ZV))
    b.hit(((XM + XV) / 2, VTOP - 0.1, (ZN + ZV) / 2 + 0.15), (XV - XM, 0.2, ZV + 0.3 - ZN))
    for way, a, c, y0, y1, at in (("e", ZN + T, ZS - 0.32, ROOF, RIM, XW + T), ("s", XW + T, XM - T, ROOF, RIM, ZN + T), ("w", ZN + T, ZS - 0.32, ROOF, RIM, XM - T), ("w", ZV + T, ZE - T, ROOF2, RIM2, XE - T), ("n", XM, XE - T, ROOF2, RIM2, ZE - T)):
        b.rect(way, a, c, y0, y1, at, "cream")
    b.rect("s", XM, XE - T, ROOF2, RIM2, ZV + 0.3, "cream")
    for x0, x1, z0, z1, y in ((XW, XW + T, ZN, ZS - 0.32, RIM), (XW + T, XM, ZN, ZN + T, RIM), (XM - T, XM, ZN + T, ZS - 0.32, RIM), (XM, XE, ZE - T, ZE, RIM2), (XE - T, XE, ZV, ZE - T, RIM2), (XM, XE - T, ZV, ZV + 0.3, RIM2)):
        b.rect("u", x0, x1, z0, z1, y, "cream")
    b.block((-2.8, ROOF + 0.57, -3.6), (1.92, 1.14, 1.6), "iron", solid=True, pics={w: k["cage"] for w in "nsew"})

    # --- the billboard, the loans board, the brass balls, the awning, the camera ---
    mid = (XW + XM) / 2
    b.block((mid, 4.92, ZS - 0.15), (6.98, 1.26, 0.38), "blue", solid=True, sides="nsewd")
    b.block((mid, 5.61, ZS - 0.15), (7.14, 0.12, 0.5), "gold", solid=True, sides="nsewud")
    b.show("s", mid - 2.9, mid + 2.9, 4.43, 5.41, ZS + 0.075, k["sign"])
    b.block((3.08, 4.3, ZE - 0.13), (4.46, 0.62, 0.36), "blue", solid=True, sides="nsewd")
    b.block((3.08, 4.66, ZE - 0.13), (4.58, 0.1, 0.46), "gold", solid=True, sides="nsewud")
    b.show("s", 1.28, 4.88, 4.06, 4.54, ZE + 0.085, k["loans"])
    bx, by = XM - 0.12, 3.72
    b.block((bx, by, ZS + 0.05), (0.14, 0.74, 0.1), "iron", solid=True, sides="nsewud")
    b.bar((bx, by + 0.24, ZS + 0.06), (bx + 0.34, by + 0.24, ZS + 0.8), 0.07, 0.07, "iron")
    b.bar((bx, by - 0.26, ZS + 0.06), (bx + 0.28, by + 0.2, ZS + 0.64), 0.06, 0.06, "iron")
    for x, y, z in ((0.34, 0.0, 0.8), (0.12, -0.33, 0.66), (0.56, -0.33, 0.66)):
        b.turned(bx + x, ZS + z, [(by + y - 0.2, 0.0), (by + y - 0.1, 0.17), (by + y + 0.1, 0.17), (by + y + 0.2, 0.0)], "brass", n=7)
    b.slope([(-1.18, 2.52, ZS + 0.98), (0.78, 2.52, ZS + 0.98), (0.78, 2.72, ZS), (-1.18, 2.72, ZS)], "blue", under="iron", edge="gold", thick=0.13, edges=(0, 1, 3))
    b.bar((0.66, 3.02, ZS), (0.6, 2.96, ZS + 0.34), 0.07, 0.07, "iron")
    b.bar((0.66, 3.06, ZS + 0.2), (0.44, 2.88, ZS + 0.6), 0.2, 0.18, "white")
    b.bar((0.42, 2.865, ZS + 0.63), (0.43, 2.875, ZS + 0.61), 0.12, 0.12, "iron")

    # --- behind ---
    b.block((-3.8, 1.6, ZN - 0.08), (0.52, 0.68, 0.16), "steel", pics={"n": k["meter"]}, sides="newud")
    b.block((-3.8, 3.24, ZN - 0.05), (0.09, 2.6, 0.08), "iron", sides="newu")
    b.block((-1.2, 3.45, ZN - 0.1), (0.38, 0.26, 0.2), "lamp", sides="newud")
    b.block((XV + 0.03, 2.85, -5.0), (0.06, 0.42, 0.9), "iron", sides="nseud")

    # --- the shop ---
    b.block((-3.35, 0.4, ZS - 0.66), (3.2, 0.72, 0.66), "oak", solid=True, sides="newu")
    b.block((-4.25, 0.58, 2.2), (0.86, 1.08, 3.6), "oak", solid=True, pics={"e": k["case"], "w": k["case"]}, sides="nsew")
    u = k["case_top"].uv(0, 0, 3.6, 0.86)
    b.picture([(-4.68, 1.12, 4.0), (-4.68, 1.12, 0.4), (-3.82, 1.12, 0.4), (-3.82, 1.12, 4.0)][::-1], u[1:] + u[:1])
    b.show("s", -5.7, -0.1, 0.1, 2.2, ZN + T + 0.04, k["back"])
    for x in (-0.71, 3.07):
        b.block((x, 0.56, -1.1), (3.78, 1.04, 0.76), "oak", solid=True, pics={"s": k["counter"], "n": k["counter"]}, sides="nsew" if x < 0 else "nse")
    b.block((1.18, 1.11, -1.1), (7.68, 0.06, 0.86), "steel", sides="nsewud")
    for i in range(9):
        b.block((-2.5 + i * 0.92, 1.6, -1.1), (0.05, 0.92, 0.05), "iron", sides="nsew")
    b.block((1.18, 1.58, -1.1), (7.44, 0.04, 0.04), "iron", sides="nsud")
    b.block((1.18, 2.1, -1.1), (7.56, 0.1, 0.12), "blue", sides="nsewud")
    b.hit((1.18, 1.62, -1.1), (7.56, 1.04, 0.1))
    b.block((4.45, 1.12, -5.2), (1.7, 2.16, 1.55), "iron", solid=True, pics={"w": k["safe"]}, sides="nsewu")
    for x, y, z in ((-1.8, C1, 3.6), (-1.8, C1, -3.8), (2.9, C2, 2.6), (2.4, C3, -5.0)):
        b.block((x, y - 0.05, z), (2.1, 0.1, 0.26), "lamp", sides="nsewd")
    b.show("e", -5.8, -0.6, 0.95, 2.85, XW + T + 0.04, k["wall"])

    notes = ("Oxgate's highway pawnshop, 1991: 12.3 x 16.4 m, a hall of 4.5 m behind a billboard of 5.7 m, a loan wing of 4.2 m and a concrete "
             "vault. One door on the whole building, 1.45 x 2.30 m, step free, with a camera over it. Showcase, barred counter with a way "
             "round its west end, a vault with a safe. One image, 1024 across, painted by the script; the block is the role `wall`, for the "
             "game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(XW, XM, 0, RIM, ZN, ZS, "nswu", proud=0.15, deep=0.35)
        f.poly([(XM, 0, ZE), (XM, 0, ZS), (XM, RIM, ZS), (XM, RIM, ZE)], (1, 0, 0), proud=0.15, deep=0.3)
        f.poly([(XM, RIM2, ZV), (XM, RIM2, ZE), (XM, RIM, ZE), (XM, RIM, ZV)], (1, 0, 0), proud=0.15, deep=0.3)
        f.poly([(XM, VTOP, ZN), (XM, VTOP, ZV), (XM, RIM, ZV), (XM, RIM, ZN)], (1, 0, 0), proud=0.15, deep=0.3)
        f.box(XM, XE, 0, RIM2, ZV + 0.3, ZE, "se", proud=0.15, deep=0.3)
        f.poly([(XM, RIM2, ZV + 0.3), (XE, RIM2, ZV + 0.3), (XE, RIM2, ZE), (XM, RIM2, ZE)], (0, 1, 0), proud=0.05, deep=0.4)
        f.poly([(XM, VTOP, ZV + 0.3), (XE, VTOP, ZV + 0.3), (XE, RIM2, ZV + 0.3), (XM, RIM2, ZV + 0.3)], (0, 0, -1), proud=0.5, deep=0.3)
        f.box(XM, XV, 0, VTOP, ZN, ZV + 0.3, "nseu", proud=0.12, deep=0.3)
        f.box(mid - 3.55, mid + 3.55, 4.3, 5.67, ZS - 0.4, ZS + 0.1, "nsewud", proud=0.12, deep=0.12)
        f.box(0.8, 5.35, 4.0, 4.71, ZE - 0.36, ZE + 0.1, "nseud", proud=0.12, deep=0.12)
        f.box(-3.76, -1.84, ROOF, ROOF + 1.14, -4.4, -2.8, "nsewu", proud=0.12, deep=0.12)
        a = [(-1.18, 2.4, ZS + 0.98), (0.78, 2.4, ZS + 0.98), (0.78, 2.72, ZS), (-1.18, 2.72, ZS)]
        f.poly(a, (0, 1, 0.1), proud=0.25, deep=0.05)
        f.poly(a, (0, -1, 0), proud=0.1, deep=0.25)
        for w in (1, -1):
            f.poly([(bx - 0.1, by - 0.55, ZS + 0.7), (bx + 0.8, by - 0.55, ZS + 0.7), (bx + 0.34, by + 0.3, ZS + 0.8)], (0, 0, w), proud=0.3, deep=0.3)
    b.finish(notes, tints={"wall": "#cbb682"}, shots=(("front", 38, 13, 0.85), ("back", 145, 18, 0.85)), middle=(0.0, 2.7, 0.5), far=far,
             eyes=((-0.5, 1.7, 17.0, 0), (9.5, 1.7, 13.5, 320), (-0.2, 1.7, 6.6, 325), (-3.4, 1.7, 0.0, 25), (-4.8, 1.7, -2.2, 90), (1.7, 1.7, -3.2, 140), (12.0, 1.7, -14.0, 220), (-1.0, 1.7, -2.0, 215)))


if __name__ == "__main__":
    build()
