"""Oxgate north side, the second corner: the cobbler's, painted (`oxgate_second_corner_cobbler`).

    python3 art/build.py oxgate_second_corner_cobbler

A dark red brick shop of 1889, 10 x 13 m, under a slate mansard with six dormers placed where the flat's rooms are.
Its iron shopfront is oxblood; the door stands back in a tiled porch at the corner, a boot hangs off the pier, and
inside are the counter, a wall of mended shoes, the bench with its lasts and the finishing machine.

The mansard, dormers, cornice, porch, boot and furniture are shapes. The whole front is one picture from pavement
to cornice; brackets, slates, window frames, shoes and lettering are paint. The flat's door is shut, so its rooms
are only their windows.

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

NAME = "oxgate_second_corner_cobbler"
X0, X1, Z0, Z1 = -5.0, 5.0, -7.0, 6.0
T = 0.32
H1 = 4.0                                         # the shop, to its cornice
MB, MT, IN = 4.45, 7.3, 0.8                      # the mansard: bottom, top, how far it leans in
RX, PX, RZ = 2.7, 4.4, 4.5                       # the porch: its west side, the corner pier, its back

PLAIN = {
    "ox": "#4a2322", "trim": "#d9d0bc", "cornice_": "#5b4a3c", "green": "#2f3a2f", "wood": "#8a6440", "leather": "#6b3f24", "iron": "#2a2d30", "gilt": "#c9a24a", "plaster": "#e2dac6", "lamp": "#f6e7b0",
    "reveal": "#8a6a58", "frame": "#4a2322", "machine": "#4f5d58",
}


def shop(r, x0, y0, x1, y1):
    """The cobbler's window: mended shoes on shelves, a lamp over the last."""
    cv.shelves(r, x0 + 0.1, y0 + 0.55, x1 - 0.1, y1 - 0.25, 3, lambda q, a, c, y, h, i: cv.shoe_row(q, a, c, y, h), back="#5a4430")
    r.fill("#6b4426", r.box(x0, y0, x1, y0 + 0.16))
    for i, x in enumerate(np.arange(x0 + 0.25, x1 - 0.5, 0.62)):                   # the best pairs, up on stands
        c = ("#8c2f26", "#26221f", "#a87a45", "#5a3420")[i % 4]
        r.fill("#c9a24a", r.box(x + 0.10, y0 + 0.16, x + 0.14, y0 + 0.28))
        r.fill(c, r.box(x, y0 + 0.28, x + 0.15, y0 + (0.68 if i % 2 else 0.46)) + r.oval(x + 0.20, y0 + 0.34, 0.15, 0.07))
        r.fill("#1c1512", r.box(x, y0 + 0.26, x + 0.34, y0 + 0.29))
    cv.lamp_in(r, (x0 + x1) / 2, y1 - 0.45, y1)


def paint(b):
    k = {}

    def eaves(r):                                                               # brown wood, brackets, a row of dentils
        r.fill("#5b4a3c")
        r.fill("#d9d0bc", r.box(0, 0, r.mw, 0.12))
        for x in np.arange(0, r.mw, 0.16):
            r.shade(r.box(x, 0.0, x + 0.07, 0.10), op.SOOT, 0.7)
        r.light(r.box(0, 0.40, r.mw, 0.45), "#ffffff", 0.25)
        r.shade(r.box(0, 0.12, r.mw, 0.17), op.NIGHT, 0.5)
        for x in np.arange(0.4, r.mw, 1.25):
            r.fill("#6f5b49", r.box(x, 0.02, x + 0.16, 0.40))
            r.shade(r.box(x + 0.16, 0.02, x + 0.21, 0.38), op.NIGHT, 0.6)
            r.light(r.box(x, 0.02, x + 0.02, 0.40), "#ffffff", 0.3)
    cv.strips(b, 20, {
        "brick": (3.2, 36, lambda r: (op.brick(r, "wall"), cv.runs(r, 14, r.mh, (0.4, 1.6), "#8c857c", 0.35)), "wall", "zero"),
        "base": (1.6, 30, lambda r: op.brick(r, "#5a2a21"), "painted", "zero"),
        "slates": (3.0, 36, lambda r: cv.slate(r, "#596069", 0.2, 0.28)),
        "eaves": (0.45, 44, eaves, "painted", "foot"),
        "lined": (3.2, 28, lambda r: cv.lined(r, "#4f3a2c", "#e2dac6", 1.2, matchboard=True, rail="#3a281e", top="#c9bfa4", skirting="#2a1d16")),
        "panel": (3.3, 36, lambda r: (r.fill("#4a2322"), r.mottle(0.5, 0.8, 0.08), [r.raised(x + 0.05, 0.1, x + 0.78, 0.68, 0.035, sunk=True) or r.raised(x + 0.05, 0.8, x + 0.78, 3.1, 0.035, sunk=True) for x in np.arange(0, 20, 0.833)])),
        "boards": (1.4, 30, lambda r: cv.boards(r, "#7a5c40", 0.13)), "roof": (2.0, 28, cv.felt), "paving": (1.5, 30, lambda r: cv.ground(r, "#939089", joint=1.2))})

    w = X1 - X0
    r = b.piece(w, H1, 52, name="shopfront")
    op.brick(r, "#8a4334")
    r.shade(r.box(0, 0, w, 0.5) * op.ramp(-r.Y, -0.5, 0.0), op.SOOT, 0.4)
    ox = "#4a2322"
    r.fill(ox, r.box(0.6, 0, 9.4, H1))
    r.mottle(0.6, 0.5, 0.06)
    for i in range(3):
        a = 0.74 + 2.29 * i
        r.raised(a + 0.05, 0.12, a + 2.1, 0.62, 0.04, sunk=True)
        cv.show_window(r, a, 0.74, a + 2.17, 3.22, shop, ox, 1, transom=0.45, warm="#a06a38", dark="#4a3626", seed=0.7 * i)
    for x in (0.60, 2.86, 5.15, 7.48, 9.28):                                     # slim iron columns
        r.fill(op.mix(ox, "#ffffff", 0.10), r.box(x, 0, x + 0.13, 3.28))
        r.light(r.box(x + 0.02, 0.1, x + 0.04, 3.2), "#ffffff", 0.4)
        r.fill("#c9a24a", r.box(x - 0.02, 3.14, x + 0.15, 3.24))
    r.raised(0.62, 3.30, 9.38, 3.98, 0.04)
    q = r.cut(0.85, 3.36, 6.95, 3.92, name="shop sign")
    cv.signboard(q, "THE SOLE SURVIVOR", "#efe8d6", "#4a2322", edge="#c9a24a", second="BOOTS AND SHOES MENDED SINCE 1889")
    q = r.cut(7.25, 3.40, 9.15, 3.90, name="flat to let")
    cv.signboard(q, "KEYS CUT", "#4a2322", "#d9b95a", edge="#c9a24a", serif=False)
    k["front"] = r

    st = "#5f3226"
    k["long"] = cv.shop_window(b, 3.6, 2.2, shop, ox, 3, px=46, trim=st, sill=0.12, head=0.26, sides=0.12, name="side street window", warm="#a06a38", dark="#4a3626", seed=1.9)
    k["in"] = inner_window(b, 2.3, 2.2, 1, 2, frame=ox, wall="#e2dac6", px=24, meet=0.8, seed=1.0, land="#8d8878", name="window inside")
    b.windows = {}
    small = outer_window(b, 1.0, 1.6, 2, 2, "#d9d0bc", st, px=40, blinds=(0.3, 0.3), seed=1.0)
    for q in ((1.0, 1.6), (1.1, 1.5), (0.9, 1.0)):
        b.windows[q] = (small, k["in"])
    for key, w, h, n, bl_ in (("dorm", 1.2, 1.9, 1, (0.45,)), ("dorm2", 2.0, 1.8, 3, (0.2, 0.0, 0.35))):
        r = b.piece(w, h, 42, name={"dorm": "dormer", "dorm2": "wide dormer"}[key])
        r.fill("#d9d0bc")
        r.mottle(0.3, 0.8, 0.06)
        for x in (0.0, w - 0.13):
            r.raised(x + 0.01, 0.2, x + 0.12, h - 0.14, 0.02)
        cv.lights(r, 0.15, 0.17, w - 0.15, h - 0.15, n, 2, "#7a2f2a", 0.05, bl_, 1.0 if n > 1 else 0.0, 0.2, 0.5)
        r.fill("#efe8d6", r.box(0, 0.08, w, 0.16))
        r.shade(r.box(0, 0, w, 0.08), op.SOOT, 0.6)
        k[key] = r
    r = b.piece(3.6, 0.45, 50, name="side sign")
    cv.signboard(r, "HEELS WHILE YOU WAIT", "#efe8d6", "#4a2322", edge="#4a2322", serif=False)
    k["side"] = r
    r = b.piece(1.5, 3.3, 44, name="porch window")
    r.fill(ox)
    r.raised(0.08, 0.1, 1.42, 0.62, 0.04, sunk=True)
    cv.show_window(r, 0.08, 0.74, 1.42, 3.2, shop, ox, 1, transom=0.45, warm="#a06a38", dark="#4a3626", seed=2.4)
    k["porch"] = r
    r = b.piece(1.7, 1.5, 40, name="porch floor")
    cv.tiles(r, "#d6d0c2", "#c6bfae", 0.10, joint=0.012)
    for x0, y0, x1, y1 in ((0.08, 0.08, 1.62, 0.16), (0.08, 1.34, 1.62, 1.42), (0.08, 0.08, 0.16, 1.42), (1.54, 0.08, 1.62, 1.42)):
        r.fill("#4a2322", r.box(x0, y0, x1, y1), 0.8)
    r.letters("MIND THE NAILS", 0.85, 0.66, 0.13, "#4a2322", thick=0.22, thin=0.16, gap=0.25, serif=False)
    k["mat"] = r
    r = b.piece(5.2, 2.55, 40, name="mended shoes")
    cv.shelves(r, 0, 0, 5.2, 2.55, 6, lambda q, a, c, y, h, i: cv.shoe_row(q, a, c, y, h), back="#3a281e", wood="#8a6440")
    k["shoes"] = r
    r = b.piece(3.3, 1.0, 34, name="counter")
    r.fill("#8a6440")
    r.mottle(1.2, 0.15, 0.1)
    for i in range(4):
        r.raised(0.04 + 0.82 * i, 0.12, 0.78 + 0.82 * i, 0.9, 0.035)
    k["counter"] = r
    r = b.piece(3.4, 1.3, 40, name="work bench")                                  # drawers below, tools and lasts against the wall
    r.fill("#6f4d30")
    for i in range(5):
        r.raised(0.05 + 0.67 * i, 0.5, 0.65 + 0.67 * i, 0.82, 0.02)
        r.fill("#c9a24a", r.oval(0.35 + 0.67 * i, 0.66, 0.03, 0.03))
    r.fill("#2a1d16", r.box(0.05, 0, 3.35, 0.46))
    r.fill("#8a6440", r.box(0, 0.84, 3.4, 0.92))
    r.fill("#e2dac6", r.box(0, 0.92, 3.4, 1.3))
    for i, x in enumerate(np.arange(0.15, 3.2, 0.27)):
        r.fill(("#4f4a44", "#a87a45")[i % 2], r.box(x, 0.94, x + 0.05, 1.22) + r.box(x - 0.05, 1.16, x + 0.10, 1.24) * (i % 2))
    k["bench"] = r
    r = b.piece(1.8, 1.2, 30, name="finishing machine")
    r.fill("#4f5d58")
    r.raised(0.05, 0.05, 1.75, 1.0, 0.04)
    r.fill("#1f2423", r.box(0.2, 0.5, 1.6, 0.9))
    r.fill("#c0432e", r.oval(1.5, 0.3, 0.06, 0.06))
    r.letters("KEEP FINGERS", 0.8, 0.26, 0.10, "#e6dcc0", thick=0.2, thin=0.15, gap=0.25, serif=False)
    k["machine"] = r
    r = b.piece(0.5, 0.5, 40, name="brush")
    r.fill("#8f6a3e")
    r.shade(((np.hypot(r.X - 0.25, r.Y - 0.25) / 0.06) % 1.0 < 0.4) * 1.0, op.SOOT, 0.4)
    r.fill("#2a2d30", r.oval(0.25, 0.25, 0.05, 0.05))
    k["brush"] = r
    r = b.piece(0.7, 0.7, 34, name="wheel")
    cv.wheel_face(r)
    k["wheel"] = r

    b.doors = {}
    for key, c, n, g in (("door", "#2f3a2f", "shop door", True), ("yard", "#3f4a3a", "yard door", False)):
        r = b.piece(1.0, 2.35, 38, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#8a6440", "#6b4426", "#2a1d16", px=30)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "ox", "ox", "wood"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1280, seed=1889), [(X0 + 0.1, RX - 0.03, 0.0, 3.97, Z0 + 0.1, Z1 - 0.1), (RX - 0.05, X1 - 0.1, 0.0, 3.97, Z0 + 0.1, RZ - 0.03)], px=42)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground, the front, the porch ---
    b.floor(X0, X1, Z0, Z1, 0.04, "boards", holes=[(RX, PX, RZ, Z1)], thick=0.04)
    b.show("u", RX, PX, RZ, Z1, 0.045, k["mat"])
    b.hit(((RX + PX) / 2, 0.02, (RZ + Z1) / 2), (PX - RX, 0.04, Z1 - RZ))
    b.skirt(X0, X1, Z0, Z1, "base", out=0.03)
    b.pad(-5.0, 4.0, Z0 - 3.6, Z0, "paving", edge="paving")
    cv.front_on(b, "s", Z1, X0, X1, 0.0, k["front"], gaps=[((RX + PX) / 2, PX - RX, 0.0, 3.3)])
    b.wall("x", fz, X0, RX, 0.0, H1, 1, None, "lined", t=T, line_base=0.04)
    for a in (-4.3, -2.0, 0.3):
        b.show("n", a, a + 2.17, 0.72, 3.3, Z1 - T - 0.03, k["in"])
    b.hit(((RX + PX) / 2, (3.3 + H1) / 2, fz), (PX - RX, H1 - 3.3, T))
    b.hit(((PX + X1) / 2, H1 / 2, fz), (X1 - PX, H1, T))
    b.rect("w", Z1 - T, Z1, 0.0, 3.3, PX, "panel")
    b.rect("n", PX, X1 - T, 0.0, 3.3, Z1 - T, "panel")
    b.rect("d", RX, X1 - T, RZ, Z1, 3.3, "plaster")
    b.show("e", RZ, Z1, 0.0, 3.3, RX + 0.05, k["porch"])
    b.rect("w", RZ - 0.06, Z1 - T, 0.04, 3.96, RX - 0.05, "lined", base=0.04)
    b.hit((RX, H1 / 2, (RZ + Z1 - T) / 2), (0.1, H1, Z1 - T - RZ))
    way = (3.55, 1.3, 0.0, 2.4)
    b.wall("x", RZ, RX - 0.05, X1 - T, 0.0, 3.96, 1, "panel", "lined", gaps=[way], t=0.12, base=0.0, line_base=0.04)
    old.door(b, "x", RZ, 1, way, m, t=0.12, hinge=-1)
    b.show("s", 2.95, 4.15, 2.62, 3.12, RZ + 0.09, k["porch"].uv(0.1, 2.76, 1.4, 3.18))
    b.bar((X1, 3.3, Z1), (X1 + 0.9, 3.3, Z1 + 0.9), 0.06, 0.06, "iron")            # the boot
    b.bar((X1, 2.75, Z1), (X1 + 0.55, 3.3, Z1 + 0.55), 0.04, 0.04, "iron")
    b.block((X1 + 0.75, 2.79, Z1 + 0.75), (0.26, 0.74, 0.26), "leather", sides="nsewud")
    b.block((X1 + 0.98, 2.5, Z1 + 0.75), (0.32, 0.2, 0.26), "leather", sides="nseud")
    b.block((X1 + 0.86, 2.38, Z1 + 0.75), (0.56, 0.05, 0.28), "iron", sides="nsewd")
    b.block((X1 + 0.75, 3.18, Z1 + 0.75), (0.32, 0.06, 0.32), "gilt", sides="nsewud")

    # --- the side street, the party wall, the yard's wall ---
    long_ = (2.4, 3.6, 0.7, 2.9, k["long"], k["in"])
    g = (-4.4, 1.0, 1.0, 2.6)
    old.wall(b, "z", ex, Z0, RZ, H1, "brick", [long_, g], line="lined", out=1, glazed=[g], t=T)
    b.wall("z", ex, RZ, Z1, 0.0, H1, 1, "brick", "panel", t=T, base=0.0, line_base=0.0)
    b.show("e", 0.8, 4.4, 3.42, 3.87, X1 + 0.03, k["side"])
    b.block((X1 + 0.58, 0.12, -1.6), (1.1, 0.24, 1.4), "iron", solid=True, sides="nseu")
    g = (-3.0, 0.9, 2.2, 3.2)
    old.wall(b, "z", wx, Z0, Z1, H1, "brick", [g], line="lined", out=-1, glazed=[g], t=T)
    yard, g = (-2.6, 1.2, 0.0, 2.3), (0.6, 1.1, 1.1, 2.6)
    old.wall(b, "x", bz, X0, X1, H1, "brick", [yard, g], line="lined", out=-1, glazed=[g], t=T)
    old.door(b, "x", bz, -1, yard, m, leaf="yard", t=T)
    b.show("n", 2.9, 3.9, 0.04, 2.25, Z0 - 0.03, b.doors["yard"])
    b.slope([(4.2, 2.45, Z0 - 0.9), (2.6, 2.45, Z0 - 0.9), (2.6, 2.75, Z0), (4.2, 2.75, Z0)], "slates", under="wood", edge="trim", thick=0.06, edges=(0, 1, 3), solid=False)

    # --- the cornice, the mansard, its dormers ---
    b.block((0.0, H1 + 0.225, -0.5), (10.6, 0.45, 13.6), "eaves", sides="nsew")
    b.rect("u", X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z1 + 0.3, MB, "cornice_")
    b.rect("d", X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z1 + 0.3, H1, "cornice_")
    b.rect("d", X0 + T, X1 - T, Z0 + T, Z1 - T, 3.96, "plaster")
    b.hit((0.0, 4.2, -0.5), (10.6, 0.48, 13.6))
    lo = [(X0 - 0.05, MB, Z1 + 0.05), (X1 + 0.05, MB, Z1 + 0.05), (X1 + 0.05, MB, Z0 - 0.05), (X0 - 0.05, MB, Z0 - 0.05)]
    hi = [(X0 + IN, MT, Z1 - IN), (X1 - IN, MT, Z1 - IN), (X1 - IN, MT, Z0 + IN), (X0 + IN, MT, Z0 + IN)]
    b.loft(lo, hi, solid=True, seen=False)
    for i, look in enumerate(((0, 0.2, 1), (1, 0.2, 0), (0, 0.2, -1), (-1, 0.2, 0))):
        j = (i + 1) % 4
        b.poly([lo[i], lo[j], hi[j], hi[i]], "slates", look=look)
    b.block((0.0, MT + 0.08, -0.5), (X1 - X0 - 2 * IN + 0.24, 0.28, Z1 - Z0 - 2 * IN + 0.24), "trim", sides="nsewd")
    b.rect("u", X0 + IN - 0.12, X1 - IN + 0.12, Z0 + IN - 0.12, Z1 - IN + 0.12, MT + 0.22, "roof")

    def dormer(way, mid, sill, pic):
        w, h = pic.mw, pic.mh
        s = {"s": Z1 + 0.06, "n": Z0 - 0.06, "e": X1 + 0.06, "w": X0 - 0.06}[way]
        d = -1.2 if way in "se" else 1.2
        P = (lambda a, y, c: (a, y, c)) if way in "sn" else (lambda a, y, c: (c, y, a))
        out = 1 if way in "se" else -1
        N = lambda a, y, c: P(a, y, c)
        b.show(way, mid - w / 2, mid + w / 2, sill, sill + h, s, pic)
        for q in (-1, 1):
            a = mid + q * w / 2
            b.poly([P(a, sill, s), P(a, sill, s + d * 0.12), P(a, sill + h, s + d * 0.75), P(a, sill + h, s)], "slates", look=N(q, 0, 0))
            e = mid + q * (w / 2 + 0.15)
            top, eave = sill + h + 0.28 * w ** 0.5 + 0.18, sill + h - 0.05
            face = [P(e, eave, s + out * 0.12), P(mid, top, s + out * 0.12), P(mid, top, s + d * 0.95), P(e, eave, s + d * 0.8)]
            b.poly(face, "slates", look=N(q * 0.7, 1, 0))
            b.poly([(x, y - 0.05, z) for x, y, z in face], "trim", look=N(-q * 0.7, -1, 0))
        b.poly([P(mid - w / 2 - 0.15, eave, s + out * 0.12), P(mid + w / 2 + 0.15, eave, s + out * 0.12), P(mid, top, s + out * 0.12)], "trim", look=N(0, 0, out))
    dormer("s", -2.9, 4.65, k["dorm"])
    dormer("s", 0.9, 4.7, k["dorm2"])
    dormer("e", -3.6, 4.65, k["dorm"])
    dormer("e", 1.3, 4.72, k["dorm"])
    dormer("w", 0.2, 4.7, k["dorm"])
    dormer("n", -1.0, 4.65, k["dorm"])
    b.block((-3.9, MT + 0.95, -5.2), (0.8, 2.0, 0.7), "brick", sides="nsew")
    b.block((-3.9, MT + 1.98, -5.2), (0.95, 0.12, 0.85), "trim", sides="nsewud")
    b.block((2.4, MT + 0.6, -2.0), (0.14, 0.9, 0.14), "iron")

    # --- the shop ---
    b.block((-1.4, 0.52, 1.2), (6.6, 0.96, 0.7), "wood", solid=True, sides="e")
    for a in (-4.7, -1.4):
        b.show("s", a, a + 3.3, 0.04, 1.0, 1.55, k["counter"])
        b.show("n", a, a + 3.3, 0.04, 1.0, 0.85, k["counter"])
    b.block((-1.4, 1.03, 1.2), (6.7, 0.06, 0.8), "ox", sides="nseud")
    b.block((-3.6, 1.2, 1.15), (0.45, 0.28, 0.35), "iron")
    b.block((X0 + T + 0.2, 1.32, -1.8), (0.4, 2.56, 5.2), "wood", solid=True, pics={"e": k["shoes"]})
    b.block((0.6, 0.47, Z0 + 0.77), (3.4, 0.86, 0.9), "wood", solid=True, pics={"s": k["bench"].uv(0, 0, 3.4, 0.9)})
    for x in (-0.7, 0.4, 1.9):
        b.block((x, 1.0, Z0 + 0.8), (0.12, 0.2, 0.28), "leather")
    old.wall(b, "x", -5.4, 2.6, X1 - T, 3.96, "lined", t=0.12, line="lined", base=0.04)
    old.wall(b, "z", 2.6, Z0 + T, -5.34, 3.96, "lined", t=0.12, line="lined", base=0.04)
    b.block((3.6, 0.64, -3.4), (0.9, 1.2, 1.8), "machine", solid=True, pics={"w": k["machine"], "e": k["machine"]})
    for z in (-4.0, -3.4, -2.8):
        for w, d in (("w", -0.05), ("e", 0.05)):
            b.disc(w, (3.6 + d, 1.4, z), 0.24, None, 8, uv=k["brush"])
    b.desks.chair(-1.8, 0.04, -3.2, "n")
    b.block((-0.9, 0.29, Z1 - 0.75), (4.6, 0.5, 0.6), "ox", solid=True)
    for i, x in enumerate((-2.8, -1.9, -0.8, 0.1, 0.9)):
        b.block((x, 0.64, Z1 - 0.72), (0.14, 0.2, 0.3), "leather" if i % 2 else "iron")
    for z in (-3.5, 0.5, 3.6):
        b.block((0.0, 3.85, z), (0.4, 0.16, 0.4), "lamp", sides="nsewd")
    # --- the yard ---
    b.block((1.8, 0.58, Z0 - 0.8), (0.8, 1.08, 0.7), "green", solid=True)
    cv.bicycle(b, -4.0, Z0 - 0.85, "green", k["wheel"])

    notes = ("The second corner's cobbler: a brick shop 10 x 13 m under a slate mansard, 7.5 m to its flat top, six dormers. A step-free "
             "door 1.3 m wide at the back of a corner porch; inside a counter with a way round it, shelves, a bench, a finishing "
             "machine, and a back door to the yard. The flat's own door is shut and its windows are paint. One image, 1024 across, "
             "painted by the script; the brick is the role `wall`, for the game to tint. The shop is a part of its own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, H1, Z0, Z1, "nsew", proud=0.3)
        f.box(X0 - 0.3, X1 + 0.3, H1, MB, Z0 - 0.3, Z1 + 0.3, "nsewu", proud=0.2, deep=0.3)
        for i, look in enumerate(((0, 0.2, 1), (1, 0.2, 0), (0, 0.2, -1), (-1, 0.2, 0))):
            j = (i + 1) % 4
            f.poly([lo[i], lo[j], hi[j], hi[i]], look, proud=1.4, deep=0.3)
        f.poly([(x, MT, z) for x, _, z in hi], (0, 1, 0), proud=0.3)
        f.box(-4.3, -3.5, MT, MT + 2.0, -5.55, -4.85, "nsewu", proud=0.2)
        for w, mid, h, wide in (("s", -2.9, 1.9, 1.2), ("s", 0.9, 1.8, 2.0), ("e", -3.6, 1.9, 1.2), ("e", 1.3, 1.9, 1.2), ("w", 0.2, 1.9, 1.2), ("n", -1.0, 1.9, 1.2)):
            a, c = mid - wide / 2, mid + wide / 2
            d = {"s": (a, c, 4.65, 4.65 + h, Z1 - 0.9, Z1 + 0.06), "n": (a, c, 4.65, 4.65 + h, Z0 - 0.06, Z0 + 0.9), "e": (X1 - 0.9, X1 + 0.06, 4.65, 4.65 + h, a, c), "w": (X0 - 0.06, X0 + 0.9, 4.65, 4.65 + h, a, c)}[w]
            f.box(*d, sides=w + ("ew" if w in "sn" else "ns") + "u", proud=0.4, deep=0.3)
    b.finish(notes, tints={"wall": "#8a4334"}, shots=(("front", 40, 13, 1.25), ("back", 205, 15, 1.25)), middle=(0.0, 3.9, -0.5), far=far,
             eyes=((-1.0, 1.7, 14.5, 0), (3.6, 1.7, 9.5, 0), (13.0, 1.7, 2.0, 270), (3.5, 1.7, 3.9, 330), (-3.8, 1.7, -4.4, 130), (1.8, 1.7, 0.0, 300)))


if __name__ == "__main__":
    build()
