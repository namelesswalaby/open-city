"""Oxgate: the boathouse in the City Park, painted (`oxgate_park_boathouse`).

    python3 art/build.py oxgate_park_boathouse

A boat hall of 1926 in sage boards under a green roof with a cupola, open wide to a dock on the pond, and the ice cream
wing the city added in 1958: a flat roof, a red edge, a striped awning and a cone a person could climb. One floor runs
through the lot, dock to patio, with no gap at any door.

Walls, roofs, dock, awning, cone, boat, counters and benches are shapes. Windows, doors' boards, oars and life vests,
tubs of ice cream, menus, louvres and lettering are paint.

Game axes (x east, y up, z south), front to the south, the pond to the north, zero at the ground floor.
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

NAME = "oxgate_park_boathouse"
X0, XM, X1 = -8.7, 1.5, 8.5                                               # the hall's west wall, the party wall, the wing's east
HZ0, HZ1, IZ0, IZ1, T = -6.0, 5.2, -3.2, 6.3, 0.24                        # the hall, pond to park; the ice cream wing
HALL, HC, ICE, RIM, IC = 3.95, 3.85, 3.47, 3.82, 3.25                     # the hall's walls and ceiling; the wing's roof, edge, ceiling
RX, RY, EY = -3.6, 5.78, 4.0                                              # the hall's ridge and eaves

PLAIN = {
    "green": "#274f3b", "cream": "#efe6d0", "red": "#b9392c", "steel": "#b4bcc2", "iron": "#2b3036", "wood": "#6b4a2e", "plaster": "#efe9d8", "lamp": "#fff0b8", "reveal": "#9aa38c", "frame": "#274f3b",
    "cone": "#c99352", "pink": "#e695a8", "vanilla": "#f7f0dc", "blue": "#36658c", "oak": "#8a6340", "stone_": "#b9b19c",
}


def hall(r, x0, y0, x1, y1):
    """The boat hall seen from the park: a boat on the rack, oars against the boards, the pond's light at the back."""
    r.fill("#6b5338", r.box(x0, y0, x1, y1), 0.6)
    for x in np.arange(x0, x1, 0.16):
        r.shade(r.box(x, y0, x + 0.015, y1), op.SOOT, 0.5)
    c = (x0 + x1) / 2
    r.fill("#a9c4cc", r.box(c - 0.32, y0, c + 0.42, y0 + 0.95))
    r.fill("#5f8f94", r.box(c - 0.32, y0, c + 0.42, y0 + 0.4))
    r.fill("#a8382c", r.poly([(x0, y0 + 0.62), (c - 0.42, y0 + 0.62), (c - 0.52, y0 + 0.36), (x0, y0 + 0.36)]))
    r.fill("#efe6d0", r.box(x0, y0 + 0.57, c - 0.42, y0 + 0.62))
    for q in (0.62, 0.78):
        r.fill("#c99c62", r.line(c + q, y0, c + q + 0.06, y1 - 0.25, 0.035) + r.oval(c + q + 0.06, y1 - 0.25, 0.05, 0.16))
    cv.lamp_in(r, c + 0.1, y1 - 0.3, y1)


def vest(r, x, y, c="#db6024"):
    r.fill(c, r.box(x - 0.2, y, x - 0.02, y + 0.52) + r.box(x + 0.02, y, x + 0.2, y + 0.52) + r.box(x - 0.18, y + 0.5, x - 0.06, y + 0.66) + r.box(x + 0.06, y + 0.5, x + 0.18, y + 0.66))
    r.fill("#26221f", r.box(x - 0.2, y + 0.14, x + 0.2, y + 0.17) + r.box(x - 0.2, y + 0.34, x + 0.2, y + 0.37))
    r.fill("#f2ead6", r.box(x - 0.17, y + 0.42, x - 0.05, y + 0.47) + r.box(x + 0.05, y + 0.42, x + 0.17, y + 0.47))


def paint(b):
    k = {}

    def sage(r):
        cv.upright(r, "wall", 0.3, 0.05)
        r.shade(r.box(0, 0, r.mw, 1.2) * op.ramp(-r.Y, -1.2, 0.0) * (0.5 + r.noise(1.2, 0.8)), "#6b7a5c", 0.4)

    def ice(r):
        cv.boards(r, "#ece3cb", 0.15, long=7)
        r.shade(r.box(0, 0, r.mw, 0.6) * op.ramp(-r.Y, -0.6, 0.0), op.STAIN, 0.4)
        r.fill("#b9392c", r.box(0, 3.47, r.mw, 3.9))
        r.fill("#efe6d0", r.box(0, 3.40, r.mw, 3.47))

    def stripes(r):
        r.fill("#efe6d0")
        for x in np.arange(0.0, r.mw, 0.98):
            r.fill("#b9392c", r.box(x, 0, x + 0.49, r.mh))
        r.mottle(0.9, 0.9, 0.06)
    cv.strips(b, 24, {
        "sage": (4.0, 30, sage, "wall", "zero"), "ice": (3.84, 30, ice, "painted", "zero"), "base": (0.72, 32, lambda r: cv.rock(r, "#bdb5a0", 0.24, 0.5), "painted", "zero"),
        "boat": (3.9, 24, lambda r: cv.lined(r, "#a07a4c", "#b58d5c", 1.0, matchboard=True, rail="#274f3b", top=None, skirting="#5c3f26")),
        "parlour": (3.7, 24, lambda r: cv.lined(r, "#8fc4ac", "#f1e8d6", 1.1, matchboard=False, rail="#b9392c", top=None, skirting="#6b6a62")),
        "deck": (1.8, 28, lambda r: cv.boards(r, "#94704a", 0.15)), "tiles": (2.4, 26, lambda r: cv.tiles(r, "#e4dcc8", "#c98f8a", 0.3)), "concrete": (1.5, 26, lambda r: cv.ground(r, "#a09b90", joint=1.5)),
        "slates": (2.6, 26, lambda r: cv.slate(r, "#4a6455", 0.22, 0.3)), "roof": (2.0, 20, lambda r: cv.felt(r, "#5a5c5a")), "stripes": (1.62, 32, stripes)})
    for q in ("tiles", "stripes"):
        b.paints[q].slide = 0.0

    k["win"] = cv.shop_window(b, 2.0, 1.46, hall, "#274f3b", 3, px=46, trim="#274f3b", sill=0.12, head=0.10, sides=0.08, name="hall window", seed=0.3, warm="#8a6a40", dark="#4a3826")
    k["pond"] = outer_window(b, 1.8, 1.33, 3, 2, "#274f3b", "#274f3b", px=40, blinds=(0.0, 0.0, 0.0), seed=3.0, joints=0, meet=None, name="small paned window")
    k["cafe"] = outer_window(b, 2.2, 1.35, 3, 1, "#efe6d0", "#b9392c", px=40, blinds=(0.28, 0.28, 0.28), seed=1.0, glow=0.6, joints=0, meet=None, name="parlour window")
    k["in"] = inner_window(b, 1.9, 1.4, 3, 2, frame="#274f3b", wall="#b58d5c", px=26, meet=None, seed=1.0, name="hall window inside")
    k["in2"] = inner_window(b, 2.2, 1.35, 3, 1, frame="#efe6d0", wall="#f1e8d6", px=26, meet=None, seed=2.0, name="parlour window inside")

    r = b.piece(4.6, 0.8, 52, name="boathouse sign")
    cv.signboard(r, "THE BOATHOUSE", "#f4f0e4", "#274f3b", edge="#274f3b", second="ROWING BOATS BY THE HOUR", serif=True)
    k["sign"] = r
    r = b.piece(4.6, 0.8, 46, name="pond sign")
    cv.signboard(r, "COME IN NUMBER NINE", "#f4f0e4", "#b9392c", edge="#274f3b", second="IT HAS BEEN SINCE TUESDAY", serif=True)
    k["nine"] = r
    r = b.piece(3.4, 0.36, 50, name="ices sign")
    r.fill("#f4f0e4")
    r.letters("SUMMER ICES", 1.7, 0.08, 0.20, "#b9392c", thick=0.24, thin=0.18, gap=0.35, serif=False)
    k["ices"] = r
    r = b.piece(1.06, 0.96, 72, name="flavours")
    r.fill("#b9392c")
    r.fill("#f4f0e4", r.box(0.06, 0.06, 1.0, 0.9))
    r.letters("FLAVOURS", 0.53, 0.77, 0.085, "#b9392c", thick=0.24, thin=0.18, gap=0.2, serif=False)
    for i, (w, c) in enumerate((("PINK", "#d9708a"), ("WHITE", "#8a7a5a"), ("GREEN", "#4a9a78"), ("ALL THREE", "#274f3b"), ("BROWN IS OFF", "#7a4a2a"))):
        r.letters(w, 0.53, 0.63 - 0.12 * i, 0.07, c, thick=0.22, thin=0.17, gap=0.2, serif=False)
    k["menu"] = r
    r = b.piece(0.62, 1.36, 40, name="hatch pane")
    r.fill("#efe6d0")
    r.fill("#3f5a62", r.box(0.05, 0.08, 0.57, 1.28))
    r.fill("#8fc4ac", r.box(0.05, 0.08, 0.57, 0.5), 0.6)
    r.light(r.poly([(0.1, 0.08), (0.25, 0.08), (0.52, 1.28), (0.37, 1.28)]), "#ffffff", 0.35)
    k["pane"] = r
    r = b.piece(1.68, 2.7, 40, name="boat door")
    cv.boards(r, "#2f5c45", 0.2, upright=True)
    for y in (0.12, 1.28, 2.44):
        r.fill("#efe6d0", r.box(0.05, y, 1.63, y + 0.13))
    r.fill("#efe6d0", r.line(0.12, 0.25, 1.56, 1.3, 0.12) + r.line(0.12, 1.4, 1.56, 2.46, 0.12))
    k["barn"] = r
    r = b.piece(1.36, 0.88, 36, name="cupola")
    r.fill("#efe6d0")
    r.fill("#1f2a24", r.box(0.14, 0.26, 1.22, 0.76))
    for y in np.arange(0.29, 0.76, 0.075):
        r.fill("#3a6650", r.box(0.15, y, 1.21, y + 0.045))
    k["cupola"] = r
    r = b.piece(4.6, 1.88, 40, name="vests and oars")
    cv.boards(r, "#6b4a2e", 0.2, upright=True)
    r.fill("#3a281a", r.box(0, 0.98, 4.6, 1.03) + r.box(0, 1.76, 4.6, 1.8))
    for i in range(7):
        if i != 4:
            vest(r, 0.35 + 0.65 * i, 1.07, ("#db6024", "#db6024", "#d9a62a")[i % 3])
    for i in range(9):
        x = 0.25 + 0.5 * i
        r.fill("#c99c62", r.line(x, 0.12, x + 0.1, 0.95, 0.04) + r.oval(x + 0.01, 0.2, 0.065, 0.18))
        r.fill(("#b9392c", "#36658c", "#efe6d0")[i % 3], r.oval(x, 0.12, 0.055, 0.09))
    k["rack"] = r
    r = b.piece(2.3, 0.92, 34, name="hire counter")
    cv.boards(r, "#8a6340", 0.14, upright=True)
    r.fill("#f4f0e4", r.box(0.5, 0.25, 1.8, 0.7))
    r.letters("SIGN HERE", 1.15, 0.49, 0.12, "#274f3b", thick=0.22, thin=0.16, gap=0.2, serif=False)
    r.letters("SWIM WELL", 1.15, 0.31, 0.12, "#274f3b", thick=0.22, thin=0.16, gap=0.2, serif=False)
    k["hire"] = r
    r = b.piece(2.4, 1.3, 40, name="boats out")
    cv.blackboard(r, ("BOATS OUT",), sums=False)
    for i in range(9):
        x, y = 0.4 + 0.8 * (i % 3), 0.72 - 0.24 * (i // 3)
        r.letters(str(i + 1), x - 0.16, y, 0.13, "#dfe3da", thick=0.16, thin=0.12, gap=0.2, serif=False)
        r.letters("OUT" if i in (2, 8) else "IN", x + 0.14, y + 0.01, 0.10, "#e8b04a" if i in (2, 8) else "#9ab0a0", thick=0.16, thin=0.12, gap=0.2, serif=False)
    k["out"] = r
    r = b.piece(2.76, 0.86, 48, name="tubs")
    r.fill("#c5ccd0")
    for i, c in enumerate(("#e695a8", "#f7f0dc", "#8fd1b0", "#e695a8", "#f7f0dc", "#8fd1b0", "#7a4a2a", "#e8c050")):
        x, y = 0.36 + 0.68 * (i % 4), 0.24 + 0.38 * (i // 4)
        r.fill("#6a7278", r.oval(x, y, 0.2, 0.165))
        r.fill(c, r.oval(x, y, 0.17, 0.14))
        r.shade(r.oval(x + 0.04, y - 0.02, 0.08, 0.05), op.STAIN, 0.4)
    k["tubs"] = r
    r = b.piece(2.76, 0.92, 32, name="freezer")
    r.fill("#dfe3e2")
    r.fill("#8fc4ac", r.box(0, 0.62, 2.76, 0.80))
    for i in range(3):
        r.raised(0.05 + 0.9 * i, 0.12, 0.9 + 0.9 * i, 0.56, 0.02)
    k["freezer"] = r
    r = b.piece(1.15, 1.44, 44, name="soft ice machine")
    r.fill("#b4bcc2")
    r.fill("#e695a8", r.box(0.05, 1.08, 1.10, 1.38))
    r.letters("SOFT", 0.575, 1.16, 0.14, "#f7f0dc", thick=0.24, thin=0.18, gap=0.2, serif=False)
    r.fill("#33383c", r.box(0.15, 0.62, 1.0, 1.0))
    for x in (0.35, 0.8):
        r.fill("#dfe3e2", r.box(x - 0.05, 0.84, x + 0.05, 1.04))
        r.fill("#b9392c", r.box(x - 0.02, 0.98, x + 0.02, 1.10))
    k["soft"] = r
    r = b.piece(2.4, 1.3, 36, name="cones and jars")
    cv.shelves(r, 0, 0, 2.4, 1.3, 3, lambda q, a, c, y, h, i: [(q.fill("#c99352", q.poly([(x - 0.05, y + h * 0.62), (x + 0.05, y + h * 0.62), (x, y)])), q.fill(("#e695a8", "#f7f0dc", "#8fd1b0")[int(q.rng.integers(3))], q.oval(x, y + h * 0.68, 0.055, 0.06))) if i % 2 else q.fill(("#e8c050", "#b9392c", "#8fd1b0", "#7a4a2a")[int(q.rng.integers(4))], q.box(x - 0.045, y, x + 0.045, y + h * 0.6)) for x in np.arange(a + 0.08, c - 0.05, 0.135)], back="#d9cdb4", wood="#f4f0e4")
    k["cones"] = r
    r = b.piece(2.5, 0.5, 40, name="boat's side")
    cv.boards(r, "#36658c", 0.11)
    r.fill("#efe6d0", r.box(0, 0, 2.5, 0.07))
    r.letters("4", 0.45, 0.14, 0.24, "#efe6d0", thick=0.24, thin=0.18, gap=0.2, serif=True)
    k["boat"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#274f3b", "park door", True), ("iron", "#274f3b", "wing door", False)):
        r = b.piece(1.0, 2.35, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "green", "steel", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1926), [(X0 + 0.1, XM - 0.1, 0.0, HC + 0.02, HZ0 + 0.1, HZ1 - 0.1), (XM - 0.12, X1 - 0.1, 0.0, IC + 0.02, IZ0 + 0.1, IZ1 - 0.1)], px=38)
    k = paint(b)
    m = b.m

    # --- one floor, dock to patio: every piece touches the next ---
    b.pad(X0, XM, HZ0, HZ1, "deck")
    b.pad(XM, X1, IZ0, IZ1, "tiles")
    b.pad(X0 + 0.1, 2.8, -8.0, HZ0, "deck", edge="wood")
    b.pad(XM, X1, IZ1, 7.85, "concrete")
    b.pad(-4.95, -1.85, HZ1, 6.3, "concrete", edge="stone_")
    b.pad(3.5, 8.3, IZ0 - 1.08, IZ0, "concrete", edge="stone_")
    b.skirt(X0, XM, HZ0, HZ1, "stone_", down=0.48, out=0.0, sides="sw")
    b.skirt(XM, X1, IZ0, 7.85, "stone_", down=0.48, out=0.0, up=0.0)
    b.skirt(X0 + 0.1, 2.8, -8.0, HZ0, "wood", down=0.64, out=0.0)

    # --- the hall ---
    w, w2 = (k["win"], k["in"]), (k["pond"], k["in"])
    door, slip, way = (-3.4, 1.7, 0.0, 2.35), (-3.4, 3.4, 0.0, 2.75), (1.4, 1.5, 0.0, 2.3)
    old.wall(b, "x", HZ1 - T / 2, X0, XM, HALL, "sage", [door, (-6.5, 2.1, 0.92, 2.38) + w, (-0.55, 1.85, 0.92, 2.38) + w], line="boat", out=1, t=T)
    old.wall(b, "x", HZ0 + T / 2, X0, XM, HALL, "sage", [slip, (0.62, 1.1, 0.96, 2.32) + w2], line="boat", out=-1, t=T)
    old.wall(b, "z", X0 + T / 2, HZ0, HZ1, HALL, "sage", [(-2.7, 1.8, 1.05, 2.38) + w2, (2.1, 1.8, 1.05, 2.38) + w2], line="boat", out=-1, t=T)
    old.wall(b, "z", XM - T / 2, HZ0, IZ0, HALL, "sage", line="boat", out=1, t=T)
    old.wall(b, "z", XM - T / 2, IZ0, HZ1, HC, "boat", [way], line="parlour", out=-1, t=T, line_top=IC)
    b.rect("e", IZ0, HZ1, ICE, HALL, XM, "sage")
    b.casing("z", XM - T / 2, way, 1, "red", t=T)
    b.casing("z", XM - T / 2, way, -1, "green", t=T)
    b.casing("x", HZ0 + T / 2, slip, -1, "green", t=T, wide=0.16)
    for side, a, c, at in (("s", X0, -4.38, HZ1 + 0.04), ("s", -2.42, XM, HZ1 + 0.04), ("w", HZ0, HZ1, X0 - 0.04)):
        b.rect(side, a, c, 0.0, 0.72, at, "base")
    old.door(b, "x", HZ1 - T / 2, 1, door, m, leaves=2, t=T)
    for x in (-6.0, -0.8):
        b.block((x, 1.42, HZ0 - 0.09), (1.68, 2.7, 0.08), "green", solid=True, pics={"n": k["barn"]}, sides="newud")
    b.block((-3.4, 2.92, HZ0 - 0.09), (7.0, 0.1, 0.12), "iron", sides="nswud")
    b.rect("d", X0 + T, XM - T, HZ0 + T, HZ1 - T, HC, "plaster")

    ex, zs, zn = 5.38, HZ1 + 0.28, HZ0 - 0.28
    st = dict(under="cream", edge="green", thick=0.14)
    b.slope([(RX + ex, EY, zs), (RX + ex, EY, zn), (RX, RY, zn), (RX, RY, zs)], "slates", edges=(0, 1, 3), **st)
    b.slope([(RX - ex, EY, zn), (RX - ex, EY, zs), (RX, RY, zs), (RX, RY, zn)], "slates", edges=(0, 1, 3), **st)
    for z, s, key in ((HZ1, 1, "sign"), (HZ0, -1, "nine")):
        b.poly([(X0, HALL, z), (XM, HALL, z), (RX, RY - 0.12, z)], "sage", look=(0, 0, s))
        b.block((RX, 4.58, z + s * 0.33), (4.6, 0.8, 0.1), "green", pics={"s" if s > 0 else "n": k[key]}, sides="nsewud")
        for x in (-1.6, 1.6):
            b.bar((RX + x, 4.75, z), (RX + x, 4.75, z + s * 0.29), 0.08, 0.08, "iron")
    c = 0.68
    for side in "nsew":
        a, at = {"n": (RX, 0.4 - c), "s": (RX, 0.4 + c), "e": (0.4, RX + c), "w": (0.4, RX - c)}[side]
        b.show(side, a - c, a + c, 5.4, 6.28, at, k["cupola"])
    q = [(RX - 0.84, 6.26, 1.24), (RX + 0.84, 6.26, 1.24), (RX + 0.84, 6.26, -0.44), (RX - 0.84, 6.26, -0.44)]
    looks = ((0, 1, 1), (1, 1, 0), (0, 1, -1), (-1, 1, 0))
    for i, v in enumerate(looks):
        b.poly([q[i], q[(i + 1) % 4], (RX, 6.96, 0.4)], "slates", look=v)
    b.poly(q, "cream", look=(0, -1, 0))
    b.hit((RX, 6.1, 0.4), (1.4, 1.2, 1.4))

    # --- the ice cream wing ---
    hatch, back = (4.95, 1.7, 1.02, 2.28), (5.15, 1.25, 0.0, 2.22)
    old.wall(b, "x", IZ1 - T / 2, XM, X1, RIM, "ice", [hatch], line="parlour", out=1, t=T, line_top=IC)
    old.wall(b, "z", X1 - T / 2, IZ0, IZ1, RIM, "ice", [(2.2, 2.2, 0.95, 2.3, k["cafe"], k["in2"])], line="parlour", out=1, t=T, line_top=IC)
    old.wall(b, "x", IZ0 + T / 2, XM, X1, ICE, "ice", [back], line="parlour", out=-1, t=T, line_top=IC)
    old.wall(b, "z", XM + T / 2, HZ1 - T, IZ1, RIM, "ice", line="parlour", out=-1, t=T, line_top=IC)
    b.rect("n", XM, XM + T, 0.04, IC, HZ1 - T, "parlour")
    old.door(b, "x", IZ0 + T / 2, -1, back, m, leaf="iron", t=T)
    b.rect("d", XM, X1 - T, IZ0 + T, IZ1 - T, IC, "plaster")
    b.rect("u", XM, X1 - T, IZ0, IZ1 - T, ICE, "roof")
    b.hit(((XM + X1) / 2, ICE - 0.1, (IZ0 + IZ1) / 2), (X1 - XM, 0.2, IZ1 - IZ0))
    b.rect("n", XM, X1 - T, ICE, RIM, IZ1 - T, "red")
    b.rect("w", IZ0, IZ1 - T, ICE, RIM, X1 - T, "red")
    b.rect("n", X1 - T, X1, ICE, RIM, IZ0, "red")
    b.rect("u", XM, X1, IZ1 - T, IZ1, RIM, "red")
    b.rect("u", X1 - T, X1, IZ0, IZ1 - T, RIM, "red")
    b.show("s", 3.25, 6.65, 3.46, 3.82, IZ1 + 0.04, k["ices"])
    for a in (3.45, 5.83):
        b.show("s", a, a + 0.62, 0.98, 2.34, IZ1 + 0.04, k["pane"])
        b.show("n", a, a + 0.62, 0.98, 2.34, IZ1 - T - 0.04, k["pane"])
    b.block((4.95, 0.98, IZ1 + 0.13), (3.16, 0.09, 0.6), "steel", solid=True, sides="nsewud")
    b.show("s", 2.07, 3.13, 1.2, 2.16, IZ1 + 0.05, k["menu"])
    b.slope([(1.6, 2.5, 7.86), (8.46, 2.5, 7.86), (8.46, 2.94, IZ1), (1.6, 2.94, IZ1)], "stripes", under="cream", edge="cream", thick=0.09, edges=(0, 1, 3))
    for x in (2.05, 8.15):
        b.block((x, 1.24, 7.72), (0.13, 2.42, 0.13), "green", solid=True, sides="nsew")
    b.block((7.35, 0.45, 7.15), (1.55, 0.07, 0.46), "oak", solid=True, sides="nsewud")
    for x in (6.75, 7.95):
        b.block((x, 0.23, 7.15), (0.1, 0.38, 0.4), "green", solid=True, sides="nsew")
    b.block((7.65, ICE + 0.1, 5.45), (0.64, 0.2, 0.64), "iron", sides="nsewu")
    y = ICE + 0.2
    b.turned(7.65, 5.45, [(y, 0.1), (y + 0.95, 0.38), (y + 1.06, 0.44), (y + 1.3, 0.37), (y + 1.37, 0.28), (y + 1.5, 0.35), (y + 1.68, 0.27), (y + 1.82, 0.0)], ("cone", "pink", "pink", "pink", "vanilla", "vanilla", "vanilla"), n=8, solid=0.7)

    # --- the dock, a boat on its trestles, the bins ---
    for x in (-8.3, -5.6, -2.9, -0.2, 2.5):
        b.block((x, 0.28, -7.9), (0.2, 0.48, 0.2), "wood", solid=True, sides="nsewu")
        b.block((x, 0.56, -7.9), (0.34, 0.07, 0.1), "iron", sides="nsewud")
    for z in (-7.55, -6.5):
        b.block((-6.95, 0.28, z), (1.36, 0.48, 0.14), "wood", solid=True, sides="nsewu")
    lo = [(-7.57, 0.52, -6.3), (-6.33, 0.52, -6.3), (-6.33, 0.52, -7.85), (-7.57, 0.52, -7.85)]
    hi = [(-7.19, 0.92, -6.45), (-6.71, 0.92, -6.45), (-6.71, 0.92, -7.7), (-7.19, 0.92, -7.7)]
    b.loft(lo, hi, solid=True, seen=False)
    hull = k["boat"].uv(0, 0, 2.5, 0.5)
    b.picture([lo[1], lo[2], hi[2], hi[1]], hull)
    b.picture([lo[3], lo[0], hi[0], hi[3]], hull)
    b.poly([lo[0], lo[1], hi[1], hi[0]], "blue", look=(0, 0, 1))
    b.poly([lo[2], lo[3], hi[3], hi[2]], "blue", look=(0, 0, -1))
    b.poly(hi, "blue", look=(0, 1, 0))
    b.poly(lo, "wood", look=(0, -1, 0))
    for x in (7.15, 7.88):
        b.turned(x, IZ0 - 0.55, [(0.04, 0.26), (0.8, 0.26), (0.8, 0.29), (0.88, 0.29)], ("steel", "iron", "iron"), n=8, solid=0.8)

    # --- inside ---
    b.block((-8.12, 0.98, -0.3), (0.68, 1.88, 4.6), "wood", solid=True, pics={"e": k["rack"]}, sides="nseu")
    b.block((-0.35, 0.5, -1.6), (0.86, 0.92, 2.3), "oak", solid=True, pics={"w": k["hire"], "e": k["hire"]}, sides="nsew")
    b.block((-0.35, 0.99, -1.6), (0.96, 0.06, 2.4), "wood", sides="nsewud")
    b.show("w", -2.8, -0.4, 1.35, 2.65, XM - T - 0.04, k["out"])
    b.block((4.95, 0.5, 5.48), (2.76, 0.92, 0.86), "steel", solid=True, pics={"n": k["freezer"], "s": k["freezer"], "u": k["tubs"]}, sides="nsewu")
    b.block((7.84, 0.76, 0.6), (0.84, 1.44, 1.15), "steel", solid=True, pics={"w": k["soft"]}, sides="nswu")
    b.show("e", -2.2, 0.2, 1.3, 2.6, XM + 0.04, k["cones"])
    b.block((-3.5, HC - 0.05, 0.1), (0.26, 0.1, 1.8), "lamp", sides="nsewd")
    b.block((4.85, IC - 0.05, 2.1), (0.26, 0.1, 1.6), "lamp", sides="nsewd")

    notes = ("Oxgate's park boathouse, 1926 and 1958: 17.4 x 15.9 m, a boat hall with its ridge at 5.78 m and a flat ice cream wing. Double "
             "doors to the park, 1.70 x 2.35 m, a way 3.40 x 2.75 m to the dock, a way through to the wing and a door behind it, all on one "
             "floor with no gap between its pieces. One image, 1024 across, painted by the script; the boards of the hall are the role "
             "`wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, XM, 0, HALL, HZ0, HZ1, "nsw", proud=0.2, deep=0.3)
        f.poly([(XM, 0, HZ0), (XM, 0, IZ0), (XM, HALL, IZ0), (XM, HALL, HZ0)], (1, 0, 0), proud=0.2, deep=0.3)
        f.poly([(XM, ICE, IZ0), (XM, ICE, HZ1), (XM, HALL, HZ1), (XM, HALL, IZ0)], (1, 0, 0), proud=0.2, deep=0.3)
        f.poly([(RX + ex, EY, zs), (RX + ex, EY, zn), (RX, RY, zn), (RX, RY, zs)], (1, 1, 0), proud=0.05, deep=0.1)
        f.poly([(RX - ex, EY, zn), (RX - ex, EY, zs), (RX, RY, zs), (RX, RY, zn)], (-1, 1, 0), proud=0.05, deep=0.1)
        for z, s in ((HZ1, 1), (HZ0, -1)):
            f.poly([(X0, HALL, z), (XM, HALL, z), (RX, RY - 0.05, z)], (0, 0, s), proud=0.5, deep=0.2)
        f.box(RX - c, RX + c, 5.4, 6.28, 0.4 - c, 0.4 + c, "nsew", proud=0.1, deep=0.1)
        for i, v in enumerate(looks):
            f.poly([q[i], q[(i + 1) % 4], (RX, 6.96, 0.4)], v, proud=0.2, deep=0.1)
        f.box(XM, X1, 0, RIM, IZ0, IZ1, "se", proud=0.2, deep=0.3)
        f.box(XM, X1, 0, ICE + 0.1, IZ0, IZ1, "n", proud=0.2, deep=0.3)
        f.poly([(XM, 0, HZ1), (XM, 0, IZ1), (XM, RIM, IZ1), (XM, RIM, HZ1)], (-1, 0, 0), proud=0.2, deep=0.3)
        f.poly([(XM, ICE + 0.1, IZ0), (X1, ICE + 0.1, IZ0), (X1, RIM, IZ1), (XM, RIM, IZ1)], (0, 1, 0), proud=0.4, deep=0.5)
        a = [(1.6, 2.42, 7.86), (8.46, 2.42, 7.86), (8.46, 2.94, IZ1), (1.6, 2.94, IZ1)]
        f.poly(a, (0, 1, 0), proud=0.25, deep=0.05)
        f.poly(a, (0, -1, 0), proud=0.1, deep=0.25)
        f.box(X0 + 0.1, 2.8, -0.3, 0.04, -8.0, HZ0, "neuw", proud=0.1, deep=0.2)
        for w_ in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)):
            d = [(-0.4, 0), (0.4, 0)] if w_[2] else [(0, -0.4), (0, 0.4)]
            f.poly([(7.65, ICE + 0.2, 5.45)] + [(7.65 + dx, ICE + 1.4, 5.45 + dz) for dx, dz in d[::-1]] + [(7.65, ICE + 2.0, 5.45)], w_, proud=0.45, deep=0.45)
    b.finish(notes, tints={"wall": "#cfd6c4"}, shots=(("front", 35, 14, 0.85), ("back", 215, 16, 0.85)), middle=(0.0, 2.6, 0.0), far=far,
             eyes=((0.0, 1.7, 20.0, 0), (5.0, 1.7, 11.5, 350), (-3.4, 1.7, 4.4, 350), (-6.0, 1.7, -4.6, 125), (3.0, 1.7, -2.0, 145), (6.0, 1.7, 4.0, 290), (0.0, 1.7, -17.0, 190), (5.2, 1.7, 1.5, 180)))


if __name__ == "__main__":
    build()
