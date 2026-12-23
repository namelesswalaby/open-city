"""Main Street's shop front kit, painted: `kit_shopfront_narrow_e`, the painted brick with the wooden window (7.50 m wide,
three storeys, coping 11.65 m, its crest 12.02 m).

1902: a tall thin brick front that has been painted ever since, a wooden bay hung over the shop window. Its flaw: the last
owner to paint it did it from a ladder, and stopped where the ladder did. Above that the old coat is coming off.

Run with:  python3 art/build.py kit_shopfront_narrow_e_painted
Writes kit_shopfront_narrow_e_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
image, its guide and layout, and pictures. Brushes and shared shape: art/lib/oc_painter_main.py. To repaint it by hand:
art/hand/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import INK, mix, ramp

BASE = "kit_shopfront_narrow_e"
WALL = "#9caaac"
TRIM, LIT, DARK = "#2d3a54", "#8d9dbb", "#121826"            # the shop front and the sashes
CREAM, CLIT, CDARK = "#d9ccab", "#fbf3dc", "#6f6248"         # the bay and the cornice
DOOR = "#8a3a2a"
W0, E0, ROOF, HIGH, PARA, TOP = -3.75, 3.75, 11.13, 11.28, 11.55, 12.02    # ROOF: the slab's top, where its solid is (the old model's ROOF_Y is its middle)
CREST, OX, FOOT = -0.56, -0.68, 4.22
F2 = ((-2.98, 0.72, 4.58, 6.10), (2.22, 1.22, 4.80, 6.85))
F3 = ((-2.68, 0.96, 8.45, 10.35), (-0.56, 1.44, 8.45, 10.45), (2.22, 1.22, 8.45, 10.35))
STRIPS = ((-3.75, -3.41), (-2.24, -2.00), (3.41, 3.75))
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": "#b9b29a", "prism": ("#8aa4b8", "#c9b27a", "#a4b9c0", "#7f93b0"),
        "scene": {"shade": "#8a3f34", "wall": "#45392f", "glow": "#9a7440", "cloth": "#54688a"}}


def wall(r):
    """Brick under two coats of paint: the new one as high as the ladder went, the old one letting go above it."""
    M.brick(r, tone="#e4e0d8", joint="#d4cfc6", tints=("#dcd8cf", "#ece9e2", "#d6d2c9"), chance=0.35, vary=0.025)
    r.mottle(1.4, 1.1, 0.06, warm=False)
    r.at(W0, FOOT)
    # where the new coat stops: in strokes, higher where the reach was good
    edge = 7.02 + 0.32 * np.sin(r.X * 1.15 + 0.6) + 0.10 * np.floor(3 * r.noise(0.16, 40, 1))
    old = ramp(r.Y - edge, -0.01, 0.03)
    r.fill("#b9b0a2", old, 0.62)
    r.shade(old * ramp(r.noise(0.7, 1.3, 3), 0.35, 0.8), "#7c6d60", 0.42)
    gone = old * ((r.noise(0.34, 0.22, 3) + 0.10 * ramp(r.Y, 7.4, 10.8)) > 0.70)             # and here it is off, down to the brick
    row = np.floor((r.Y - FOOT) / 0.10)
    r.fill("#a8705a", gone, 0.92)
    r.fill("#8d5a48", gone * ((np.floor((r.X + 0.16 * (row % 2)) / 0.32) * 1.7 + row * 5.3) % 3 < 1), 0.7)
    r.shade(gone * (((r.Y - FOOT) / 0.10) % 1 < 0.17), "#d9cbb8", 0.5)
    r.light(np.clip(old * ((r.noise(0.34, 0.22, 3)) > 0.665) - gone, 0, 1), "#ffffff", 0.12)
    for x, w, y0, y1 in F2 + F3:                             # flat brick heads, standing on end
        q = r.box(x - w / 2 - 0.10, y1, x + w / 2 + 0.10, y1 + 0.26)
        r.shade(q * (((r.X - x) / 0.10) % 1 < 0.16), "#6d6458", 0.45)
        r.light(q, "#ffffff", 0.16)
        r.shade(r.box(x - w / 2 - 0.10, y1 - 0.03, x + w / 2 + 0.10, y1 + 0.02), INK, 0.35)
        r.light(r.box(x - w / 2 - 0.12, y1 + 0.26, x + w / 2 + 0.12, y1 + 0.31), "#ffffff", 0.35)
        r.shade(r.box(x - w / 2, y0 - 0.32, x + w / 2, y0 - 0.12, soft=0.06), "#5d5448", 0.42)
        M.run_off(r, x - w / 2, x + w / 2, y0 - 0.12, n=4, long=(0.2, 0.6), a=(0.25, 0.5))
    r.shade(r.box(OX - 1.2, 4.22, OX + 1.2, 4.75, soft=0.15), "#5d5448", 0.30)
    r.shade(r.box(OX - 1.34, 7.44, OX + 1.34, 7.60, soft=0.05), "#5d5448", 0.35)
    r.shade(ramp(r.Y, 10.3, 11.0) * (r.Y < 11.5), "#4e463e", 0.42)
    r.shade(1 - ramp(r.Y, 4.22, 4.6), "#5d5448", 0.30)
    M.crack(r, 1.05, 8.2, 8, way=1)


def cornice(r):
    """Painted wood, 7.5 x 0.52: nine brackets under a mould."""
    r.fill(CREAM)
    r.mottle(0.6, 0.3, 0.07)
    r.shade(r.box(0, 0, 7.5, 0.05), CDARK, 0.6)
    r.fill(CLIT, r.box(0, 0.09, 7.5, 0.12), 0.8)
    r.shade(r.box(0, 0.12, 7.5, 0.24), CDARK, 0.55)
    for k in range(9):
        x = 0.31 + 0.86 * k
        r.fill(CREAM, r.box(x - 0.07, 0.02, x + 0.07, 0.25))
        r.fill(CLIT, r.box(x - 0.07, 0.02, x - 0.04, 0.25), 0.8)
        r.shade(r.box(x + 0.07, 0.02, x + 0.13, 0.25), CDARK, 0.6)
    r.fill(CLIT, r.box(0, 0.30, 7.5, 0.33), 0.7)
    r.shade(r.box(0, 0.25, 7.5, 0.28), CDARK, 0.7)
    r.fill(CLIT, r.box(0, 0.44, 7.5, 0.50), 0.7)
    r.chips("#8c7f6a", r.Y > 0.25, much=0.76, size=0.10)
    for _ in range(9):
        r.drip(r.rng.uniform(0.2, 7.3), 0.45, r.rng.uniform(0.1, 0.3), 0.06, "#6d5a44", 0.45)


def over(r):
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(2):
        M.pane(r, 0.12 + 0.66 * k, 0.24, 0.73 + 0.66 * k, 0.86, seed=k * 1.9, warm=0.4)
    r.raised(0, 0.0, r.mw, 0.18, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.45, a=0.5)


def paint():
    a = M.Atlas(512, seed=1902)
    a.add("brick", (512, 80), (12.8, 2.0), lambda r: M.side_wall(r, tone="#d3cbc2", joint="#e4ddd2", tints=("#b9a79b", "#dcd3c9", "#c4b3a6")), wrap=True)
    a.whole("front", 40, W0, FOOT, E0, TOP, wall)
    look = dict(bulk=0.60, glass=2.84, head=2.94)
    a.add("shop1", (138, 150), (3.06, 3.34), lambda r: M.display(r, LOOK, "drape", bars=(0.667,), **look), label="shop window")
    a.add("shop2", (46, 150), (0.98, 3.34), lambda r: M.display(r, LOOK, "shelves", bars=(), **look), label="narrow shop window")
    a.add("over", (70, 44), (1.54, 1.00), over, label="light over the door")
    a.add("leaf", (44, 106), (0.98, 2.32), lambda r: M.leaf(r, DOOR))
    a.add("stair", (44, 150), (0.94, 3.34), lambda r: M.stair_door(r, DOOR, TRIM, "#d28a6c", "#2c100c", high=2.24))
    a.add("slit", (34, 70), (0.72, 1.52), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(1, 1), dress=("",), seed=5.1), label="window on the stairs")
    a.add("up1", (56, 92), (1.22, 2.05), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller45+plant",), seed=0.7), label="window")
    a.add("up2", (46, 86), (0.96, 1.90), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("slats",), seed=2.3), label="window")
    a.add("up3", (66, 90), (1.44, 2.00), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("curtain+lamp",), seed=3.9, warm=0.25), label="window")
    a.add("up4", (56, 86), (1.22, 1.90), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller62",), seed=6.0), label="window")
    a.add("oriel", (132, 112), (2.86, 2.42), lambda r: (M.bay_window(r, 0.628, CREAM, CLIT, CDARK, sill=0.48, head=0.22, dress=("curtain", "curtain+cat", "curtain"), panes=(1, 3, 1), warm=0.15, seed=1.1),
                                                       r.chips("#8c7f6a", r.Y < 0.5, much=0.78, size=0.08)), label="wooden bay")
    a.add("cornice", (300, 24), (7.5, 0.52), cornice)
    a.add("sign", (222, 18), (5.56, 0.44), lambda r: M.board(r, "#e4d9bd", TRIM))
    M.indoors(a, 3.73, "#d8c4b0", "#55606e", first="home")
    a.add("rear", (44, 60), (1.25, 1.80), M.rear_window)
    a.add("roof", (72, 72), (6.0, 6.0), M.roof)
    a.add("floor", (72, 54), (3.0, 2.25), lambda r: M.boards(r, "#94693f"))
    a.add("shelf", (78, 56), (2.6, 1.88), lambda r: M.shelf_unit(r, "#7a5b3e"))
    a.add("counter", (64, 32), (2.1, 0.98), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("tiles", (64, 52), (1.54, 1.25), lambda r: M.mosaic(r, field="#d8d0be", line=TRIM, dark="#8a3a2a"), label="tiles in the doorway")
    a.add("inwin", (66, 72), (3.06, 3.32), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (36, 24), (1.0, 0.6), M.swatch(CREAM, rough=0.12))
    a.add("slate", (36, 24), (1.0, 0.6), M.swatch("#6b7276", rough=0.2))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6a4c33"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, front, cream, trim, wood, slate = p["brick"], p["front"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv(), p["slate"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.0)
    VZ, G = S - 1.25, S - 0.10
    left, right = (-2.21, 0.85), (2.39, 3.37)
    # --- the street
    for x0, x1 in ((W, -3.45), (-2.51, -2.21), (3.37, E)):
        k.on("wall").south(x0, x1, 0.08, 3.42, S, front.uv(6.95, 0.05, 6.95 + x1 - x0, 2.75))
        for x, f, end in ((x0, k.west, W), (x1, k.east, E)):
            if abs(x - end) > 0.01:
                f(S - 0.13, S, 0.08, 3.42, x, side, tint=0.75)
        k.small = k.thin = True
        k.on("painted").box(x0, x1, 0.08, 0.60, S, S + 0.03, slate, "SUEW")
        k.small = k.thin = False
    k.entry(left, right, VZ, G, 3.42, 2.42, p["shop1"], p["shop2"], trim, over=p["over"].uv(), step="tiles", cheek2=p["shop2"].uv())
    k.door_leaf(2.29, VZ - 1.02, VZ - 0.04, 0.10, 2.40, p["leaf"].uv(), edge=wood)
    k.south(-3.45, -2.51, 0.08, 3.42, S - 0.13, p["stair"].uv())
    k.box(W, E, 3.42, 3.62, S - 0.13, S + 0.09, trim, "SUDEW")
    k.south(W, E, 3.62, 4.05, S + 0.01, trim)
    k.box(-2.22, 3.34, 3.64, 4.04, S + 0.01, S + 0.09, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.05, FOOT, S, S + 0.14, slate, "SUDEW")
    # --- upstairs
    k.on("wall").facade(front, W, E, FOOT, 7.74, S, F2, ox=W0, oy=FOOT, cut_y=(6.0,))
    k.on("wall").facade(front, W, E, 7.74, 10.96, S, F3, ox=W0, oy=FOOT)
    for w, (x, wide, y0, y1) in zip(("slit", "up1", "up2", "up3", "up4"), F2 + F3):
        k.window(p[w].uv(), x, wide, y0, y1, S, back=0.13, reveal=side, sill=slate, over=0.08, out=0.12, high=0.13)
    k.thin = True
    for x0, x1 in STRIPS:
        k.on("wall").box(x0, x1, FOOT, 10.96, S, S + 0.07, front.uv(x0 - W0, 0, x1 - W0, 10.96 - FOOT), "SEW", vs=(0.5,))
    k.on("wall").box(W, E, 7.74, 7.88, S, S + 0.12, front.uv(0, 3.55, 7.5, 3.69), "SUDEW")
    k.thin = False
    k.on("painted").oriel(p["oriel"], OX, 1.18, 0.80, 0.50, 4.72, 7.14, 4.46, 7.46, cream, slate)
    co = p["cornice"]
    k.on("painted").box(W, E, 10.96, 11.20, S, S + 0.18, cream, "SDEW", uvs={"S": co.uv(0, 0, 7.5, 0.24)})
    k.box(W, E, 11.20, 11.48, S, S + 0.40, cream, "SUDEW", uvs={"S": co.uv(0, 0.24, 7.5, 0.52)})
    a, z = CREST - 1.70, CREST + 1.70
    k.on("wall").south(W, E, 11.48, 11.55, S, front.uv(0, 7.26, 7.5, 7.33))
    k.south(a, z, 11.65, 11.94, S, front.uv(a - W0, 7.43, z - W0, 7.72))
    k.north(a, z, 11.65, 11.94, S - 0.20, b.uv(0, 0.1, 3.4, 0.39))
    for x, f in ((a, k.west), (z, k.east)):
        f(S - 0.20, S, 11.65, 11.94, x, side)
    k.on("painted")
    for x0, x1, y0, y1 in ((W, E, 11.55, 11.65), (a - 0.07, z + 0.07, 11.94, 12.02)):
        k.box(x0, x1, y0, y1, S - 0.28, S + 0.14, slate, "SNUDEW")
    # --- the rest
    k.on("wall").box(-3.39, -2.71, ROOF, 11.95, -8.14, -7.46, b.uv(0, 0, 0.7, 0.95), "NSEW")
    k.on("painted").box(-3.44, -2.66, 11.95, 12.02, -8.19, -7.41, slate, "NSUDEW")
    k.behind(ROOF, HIGH, PARA, (1.05, 1.25, 2.32), [(-1.75, 1.25, 1.30, 2.75)],
             [(x, 1.20, y0, y1) for y0, y1 in ((4.85, 6.70), (8.50, 10.25)) for x in (-1.95, 1.35)], 4.05, 1.61, 3.81,
             left, right, VZ, 3.42, 2.42, (-8.60, (0.95, 1.85, 2.44), 0.20), thick=0.28, tile=(2, 8), ceil=(2, 8))
    ct, sh = p["counter"], p["shelf"]
    k.island(-3.17, -2.27, 1.04, -0.60, 7.00, ct.uv(), ct.uv(0, 0, 0.9, 0.96), ct.uv(0, 0.88, 2.1, 0.97))
    k.island(-3.21, -2.63, 1.96, -6.00, -0.80, sh.uv(), sh.uv(0, 0, 0.6, 1.88), wood)
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30,), paint, shape, WALL, ("front", "brick"), HIGH, PARA,
                "Main Street kit, painted: the painted brick of 1902 with its wooden bay. `wall` takes the game's tint; outside "
                "2 surfaces, its room 1 in a part of its own (`inside`), one image painted by its script.",
                far={"jut": 0.35, "lip": 0.5, "crest": [(CREST - 1.70, CREST + 1.70, 11.55, 12.02, -0.20, 0.05)]})
    M.pictures(BASE + "_painted", 30, 12.0, 7.5, ("front", "back", "in", 1.62))
