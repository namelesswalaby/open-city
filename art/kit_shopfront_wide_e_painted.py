"""Main Street's shop front kit, painted: `kit_shopfront_wide_e`, the lodge hall (12.00 m wide, three storeys, coping
12.05 m, its east crest 12.52 m).

1908: long thin buff bricks between piers of burnt dark ones, a copper window hung out over the walk and gone green, and
a hall on the top floor with tall round-headed windows. Its flaw: one of those arches was bricked up when the lodge
partitioned its hall, with one mean little window left in it.

Run with:  python3 art/build.py kit_shopfront_wide_e_painted
Writes kit_shopfront_wide_e_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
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
from oc_painter_main import INK, flip, mix, ramp

BASE = "kit_shopfront_wide_e"
WALL = "#c19a62"
TRIM, LIT, DARK = "#34433d", "#93a79c", "#141c19"
COPPER, CLIT, CDARK = "#5b8f7c", "#b4d6c4", "#23423a"
DOOR = "#54301f"
LIME = "#d3cec2"
W0, E0, ROOF, HIGH, PARA, TOP = -6.0, 6.0, 11.54, 11.72, 12.05, 12.52
CREST, OX = 1.51, -3.60
F2 = ((-0.35, 1.24, 5.05, 7.15), (1.51, 1.24, 5.05, 7.15), (3.37, 1.24, 5.05, 7.15), (5.12, 0.76, 4.80, 6.45))
F3 = ((-4.35, 1.10, 8.80, 10.45), (-2.85, 1.10, 8.80, 10.45), (5.12, 0.76, 8.55, 10.15))
ARCH = (-0.25, 1.51, 3.27)                                   # 1.18 wide, sill 8.75, spring 10.21, top 10.80; the last one is shut
SMALL = (3.27, 0.62, 9.02, 9.86)
PIL = ((-5.79, 0.42), (-1.42, 0.42), (4.41, 0.36), (5.82, 0.36))
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": "#8fa79a", "prism": ("#6f9a92", "#a7c4b4", "#5d7d78", "#cfd8bc"),
        "scene": {"shade": "#3d6a5c", "wall": "#4d3d2c", "glow": "#9c743e", "cloth": "#6a4a5c"}}
ROMAN = dict(tone="#ded6c6", joint="#c4baa8", tints=("#d2c6b0", "#ece6d8", "#cabda6", "#e2d4ba"), gap=0.014, chance=0.45, vary=0.04, long=0.46, high=0.09)
BURNT = dict(tone="#6e4c38", joint="#a08c76", tints=("#5a3a2c", "#80583e", "#4c342a", "#74503c"), gap=0.014, chance=0.6, vary=0.05, long=0.24, high=0.09)


def wall(r):
    """The long thin bricks, burnt ones round every head, and one arch filled in."""
    M.brick(r, **ROMAN)
    r.mottle(1.8, 1.4, 0.08, warm=False)
    r.at(W0, 4.46)
    burnt = "#6b5648"
    for x in ARCH:                                           # a ring of burnt bricks round each arch
        rad, a = np.hypot(r.X - x, r.Y - 10.21), np.arctan2(r.Y - 10.21, r.X - x)
        q = (rad > 0.59) * (rad < 0.86) * (r.Y > 10.21)
        r.fill(burnt, q, 0.9)
        r.light(q * ((a / 0.13) % 1 < 0.14), "#e8ddc8", 0.55)
        r.shade((rad > 0.86) * (rad < 0.90) * (r.Y > 10.21), INK, 0.4)
        r.fill("#e9e2d2", r.poly([(x - 0.10, 10.76), (x + 0.10, 10.76), (x + 0.15, 11.12), (x - 0.15, 11.12)]))
        for s in (-1, 1):
            r.fill("#e9e2d2", r.box(x + s * 0.725 - 0.15, 10.06, x + s * 0.725 + 0.15, 10.21))
            r.shade(r.box(x + s * 0.725 - 0.15, 10.01, x + s * 0.725 + 0.15, 10.06), INK, 0.4)
    x = ARCH[2]                                              # the shut one: newer bricks, set back a little, never quite level
    q = (r.box(x - 0.59, 8.75, x + 0.59, 10.21) + ((np.hypot(r.X - x, r.Y - 10.21) < 0.59) & (r.Y > 10.2))) > 0
    v = (r.Y - 8.75 + 0.012 * (r.X - x)) / 0.12
    row = np.floor(v)
    u = (r.X + 0.13 * (row % 2)) / 0.26
    r.fill("#d8c6b4", q)
    r.fill("#c8b2a0", q * ((np.floor(u) * 1.3 + 7.3 * row) % 3 < 1), 0.8)
    r.shade(q * ((v % 1 < 0.13) | (u % 1 < 0.06)), "#8a7868", 0.7)
    r.shade(q * (r.X < x - 0.50), INK, 0.4)
    r.shade(q * (np.hypot(r.X - x, r.Y - 10.21) > 0.49) * (r.Y > 10.2), INK, 0.4)
    r.fill("#b9ab98", r.box(x - 0.42, 9.86, x + 0.42, 10.00))
    M.run_off(r, x - 0.3, x + 0.3, 9.0, n=4, long=(0.2, 0.7), a=(0.3, 0.6))
    for x, w, y0, y1 in F2 + F3:                             # flat heads of burnt bricks on end, a pale key in each
        q = r.box(x - w / 2 - 0.10, y1, x + w / 2 + 0.10, y1 + 0.27)
        r.fill(burnt, q, 0.9)
        r.light(q * (((r.X - x) / 0.10) % 1 < 0.14), "#e8ddc8", 0.5)
        r.fill("#e9e2d2", r.poly([(x - 0.09, y1), (x + 0.09, y1), (x + 0.13, y1 + 0.33), (x - 0.13, y1 + 0.33)]))
    for x, w, y0 in [(c[0], c[1], c[2]) for c in F2 + F3] + [(c, 1.18, 8.75) for c in ARCH]:
        r.shade(r.box(x - w / 2, y0 - 0.34, x + w / 2, y0 - 0.14, soft=0.06), "#6d5a44", 0.42)
        M.run_off(r, x - w / 2, x + w / 2, y0 - 0.14, n=5, long=(0.2, 0.55), a=(0.3, 0.55))
    for y in (7.62, 7.80):                                   # two thin dark courses over the first floor, small squares between
        r.fill(burnt, r.box(W0, y, E0, y + 0.07), 0.85)
    r.fill(burnt, r.box(W0, 7.69, E0, 7.80) * ((r.X % 0.40) < 0.11), 0.85)
    q = r.box(W0, 11.20, E0, 11.47)                          # little brick brackets under the cornice
    r.fill(burnt, q * ((r.X % 0.56) < 0.20), 0.9)
    r.shade(q * ((r.X % 0.56) > 0.20) * ((r.X % 0.56) < 0.30), INK, 0.45)
    r.shade(r.box(W0, 11.40, E0, 11.48), INK, 0.4)
    r.fill("#e9e2d2", r.box(CREST - 1.3, 12.11, CREST + 1.3, 12.35))             # a stone with nothing cut in it
    r.raised(CREST - 1.3, 12.11, CREST + 1.3, 12.35, 0.03)
    for dx in (-1.9, 1.9):
        r.fill(burnt, r.poly([(CREST + dx - 0.18, 12.23), (CREST + dx, 12.08), (CREST + dx + 0.18, 12.23), (CREST + dx, 12.38)]))
    q = r.box(OX - 1.2, 4.0, OX + 1.2, 4.95)                 # what copper does to a wall
    r.fill("#a9c4b2", q * r.noise(0.10, 0.7, 2) ** 2, 0.55)
    r.shade(r.noise(1.0, 1.8, 3) ** 2, "#7a6850", 0.34)
    r.shade(ramp(r.Y, 11.2, 11.95) * (r.Y < 12), "#5a4a42", 0.3)


def burnt(r):
    """The dark piers' bricks, 0.44 x 3.44 m."""
    M.brick(r, **BURNT)
    r.mottle(0.5, 0.6, 0.08)
    r.shade(r.box(0, 0, 0.03, r.mh) + r.box(r.mw - 0.03, 0, r.mw, r.mh), INK, 0.35)
    r.splash(0.5)


def copper(r):
    M.bay_window(r, r.mw * 0.226, COPPER, CLIT, CDARK, sill=0.50, head=0.24, dress=("curtain", "roller34", "roller58+plant", "curtain"), panes=(1, 2, 2, 1), warm=0.1, seed=1.2, lights=2)
    r.fill("#8a5a3a", (r.noise(0.25, 0.18, 2) > 0.72) * (r.Y < 0.5), 0.55)       # where it is still brown
    for _ in range(8):
        r.drip(r.rng.uniform(0.1, r.mw - 0.1), 0.50, r.rng.uniform(0.2, 0.45), 0.05, "#c4e0d0", 0.5)


def paint():
    a = M.Atlas(512, seed=1908)
    a.add("brick", (512, 80), (12.88, 1.98), lambda r: M.side_wall(r, **ROMAN), wrap=True)
    a.whole("front", 34, W0, 4.46, E0, TOP, wall)
    look = dict(bulk=0.64, glass=2.88, head=3.01)
    a.add("shop0", (46, 142), (1.08, 3.50), lambda r: M.display(r, LOOK, "steps", bars=(), **look), label="narrow shop window")
    a.add("shop1", (132, 142), (3.30, 3.50), lambda r: M.display(r, LOOK, "steps", **look), label="shop window")
    a.add("shop2", (116, 142), (2.88, 3.50), lambda r: M.display(r, LOOK, "shelves", bars=(), **look), label="shop window")
    a.add("over", (84, 44), (2.10, 1.10), over, label="light over the doors")
    a.add("leaf", (40, 100), (0.90, 2.38), lambda r: M.leaf(r, DOOR, glass=(0.30, 0.93)))
    a.add("stair", (46, 142), (1.04, 3.50), lambda r: M.stair_door(r, DOOR, TRIM, "#b98a5c", "#1e100a", high=2.30))
    up = dict(side=0.06)
    a.add("up1", (50, 84), (1.24, 2.10), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller38",), seed=0.4, **up), label="window")
    a.add("up2", (50, 84), (1.24, 2.10), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("curtain+cat",), seed=2.1, warm=0.2, **up), label="window")
    a.add("up3", (50, 84), (1.24, 2.10), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("slats+boxes",), seed=3.7, **up), label="window")
    a.add("slit", (30, 66), (0.76, 1.65), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(1, 1), dress=("",), seed=5.1, **up), label="window on the stairs")
    a.add("up5", (44, 66), (1.10, 1.65), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller70",), seed=6.3, **up), label="window")
    a.add("hall", (50, 86), (1.18, 2.05), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("drapes+lamp",), seed=7.7, warm=0.25, meet=0.42, arch=0.59, **up), label="hall window")
    a.add("small", (28, 34), (0.62, 0.84), lambda r: M.sash(r, "#d8d2c0", "#f4f0e4", "#4a463c", lites=(1, 1), dress=("",), seed=9.0, side=0.05), label="the little window")
    a.add("oriel", (124, 104), (2.92, 2.54), copper, label="copper window")
    a.add("burnt", (26, 146), (0.44, 3.44), burnt, label="burnt brick pier")
    a.add("band", (320, 12), (12.0, 0.20), lambda r: M.brick(r, **dict(BURNT, long=0.10, high=0.22)), label="burnt brick band")
    a.add("sign", (244, 13), (9.72, 0.46), lambda r: M.board(r, "#3f3a33", "#b9d2c2"))
    M.indoors(a, 3.93, "#c8cfb4", "#54463a", first="gifts")
    a.add("rear", (46, 60), (1.30, 1.75), M.rear_window)
    a.add("roof", (72, 72), (6.0, 6.0), M.roof)
    a.add("floor", (72, 54), (3.0, 2.25), M.boards)
    a.add("shelf", (78, 46), (2.6, 1.6), lambda r: M.shelf_unit(r, "#6e5339"))
    a.add("counter", (64, 32), (2.1, 1.0), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("tiles", (74, 48), (2.1, 1.35), lambda r: M.mosaic(r, field="#d5cec0", line="#3f6a5c", dark="#54301f"), label="tiles in the doorway")
    a.add("inwin", (70, 72), (3.6, 3.48), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (36, 36), (1.0, 1.0), lambda r: M.stone(r, LIME))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("copper", (36, 24), (1.0, 0.6), M.swatch(COPPER, seam=0.33, rough=0.2), label="copper sheet")
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#5f4530"))
    return a.paint(), a.sheet


def over(r):
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(3):
        M.pane(r, 0.12 + 0.63 * k, 0.24, 0.72 + 0.63 * k, 0.96, seed=k * 1.9, warm=0.4)
    r.raised(0, 0.0, r.mw, 0.18, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.45, a=0.5)


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 12.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, front, cream, trim, wood, cu = p["brick"], p["front"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv(), p["copper"].uv()
    side, dark = b.uv(0.0, 0.0, 0.3, 2.0), p["burnt"]
    VZ, G = S - 1.35, S - 0.10
    left, right = (-5.58, -4.50), (-2.40, 0.90)
    # --- the street
    k.on("painted")
    for x0, x1 in ((W, -5.58), (0.90, 1.34), (4.22, 4.60), (5.64, E)):
        k.south(x0, x1, 0.08, 3.58, S, dark.uv(0, 0, x1 - x0, 3.44))
        for x, f, end in ((x0, k.west, W), (x1, k.east, E)):
            if abs(x - end) > 0.01:
                f(S - 0.13, S, 0.08, 3.58, x, dark.uv(0, 0, 0.13, 3.44), tint=0.7)
        k.small = k.thin = True
        k.box(x0, x1, 0.08, 0.64, S, S + 0.03, cream, "SUEW")
        k.small = k.thin = False
    k.entry(left, right, VZ, G, 3.58, 2.48, p["shop0"], p["shop1"], trim, over=p["over"].uv(), step="tiles", cheek1=p["shop2"].uv(1.63, 0, 2.88, 3.50))
    k.south(1.34, 4.22, 0.08, 3.58, G, p["shop2"].uv(), vs=(0.18,))
    for x in (-4.33, -2.57):
        k.door_leaf(x, VZ - 0.90, VZ - 0.04, 0.10, 2.46, p["leaf"].uv(), edge=wood)
    k.south(4.60, 5.64, 0.08, 3.58, S - 0.13, p["stair"].uv())
    k.south(W, E, 3.58, 4.25, S + 0.01, trim)
    k.down(W, E, S - 0.13, S + 0.01, 3.58, trim, tint=0.7)
    k.box(-5.54, 4.18, 3.81, 4.27, S + 0.01, S + 0.09, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(-5.58, 4.22, 3.58, 3.66, S + 0.01, S + 0.27, cu, "SUDEW")               # a thin copper ledge
    k.box(W, E, 4.25, 4.46, S, S + 0.16, cream, "SUDEW")
    # --- upstairs
    ring = [(x, 1.18, 8.75, 10.80) for x in ARCH[:2]]
    k.on("wall").facade(front, W, E, 4.46, 8.04, S, F2, ox=W0, oy=4.46, cut_y=(6.2,))
    k.on("wall").facade(front, W, E, 8.22, 11.47, S, list(F3) + ring + [SMALL], ox=W0, oy=4.46)
    for w, (x, wide, y0, y1) in zip(("up1", "up2", "up3", "slit", "up5", "up5", "slit"), F2 + F3):
        uv = p[w].uv()
        k.window(flip(uv) if x in (-2.85,) else uv, x, wide, y0, y1, S, back=0.13, reveal=side, sill=cream, over=0.08, out=0.13, high=0.14)
    for i, (x, wide, y0, y1) in enumerate(ring):
        k.small = True
        k.round_head(front, x, wide, y0, 10.21, y1, S, x - wide / 2, x + wide / 2, back=0.14, ox=W0, oy=4.46, n=6, reveal=side)
        uv = p["hall"].uv()
        k.on("painted").south(x - wide / 2, x + wide / 2, y0, y1, S - 0.14, flip(uv) if i else uv)
        k.box(x - wide / 2 - 0.08, x + wide / 2 + 0.08, y0 - 0.14, y0, S, S + 0.13, cream, "SDEW")
        k.up(x - wide / 2 - 0.08, x + wide / 2 + 0.08, S - 0.14, S + 0.13, y0, cream)
        k.small = False
    x, wide, y0, y1 = SMALL
    k.window(p["small"].uv(), x, wide, y0, y1, S, back=0.10, reveal=side, sill=cream, over=0.05, out=0.08, high=0.09)
    k.small = True
    k.box(ARCH[2] - 0.67, ARCH[2] + 0.67, 8.61, 8.75, S, S + 0.13, cream, "SUDEW")
    k.small = False
    k.oriel(p["oriel"], OX, 1.18, 0.80, 0.54, 4.92, 7.46, 4.60, 7.86, cu, cu)
    k.on("painted").box(W, E, 8.04, 8.22, S, S + 0.14, trim, "SUDEW", uvs={q: p["band"].uv() for q in "SUD"})
    k.thin = True
    for x, w in PIL:
        for y0, y1 in ((4.46, 8.04), (8.22, 11.47)):
            k.box(x - w / 2, x + w / 2, y0, y1, S, S + 0.09, dark.uv(0, 0, w, 3.44), "SEW")
    k.thin = False
    k.box(W, E, 11.47, 11.70, S, S + 0.22, trim, "SUDEW", uvs={q: p["band"].uv() for q in "SUD"})
    k.on("wall").south(W, E, 11.70, 11.95, S, front.uv(0, 7.24, 12, 7.49))
    a, z = CREST - 2.55, CREST + 2.55
    k.south(a, z, 12.05, 12.42, S, front.uv(a - W0, 7.59, z - W0, 7.96))
    k.north(a, z, 12.05, 12.42, S - 0.28, b.uv(0, 0.1, 5.1, 0.47))
    for x, f in ((a, k.west), (z, k.east)):
        f(S - 0.28, S, 12.05, 12.42, x, side)
    k.on("painted")
    for x0, x1, y in ((W, E, 11.95), (a - 0.06, z + 0.06, 12.42)):
        k.box(x0, x1, y, y + 0.10, S - 0.30, S + 0.10, cream, "SNUDEW")
    # --- the rest
    k.on("wall")
    k.box(3.30, 5.40, ROOF, 12.40, 0.70, 4.10, b.uv(0, 0, 3.0, 0.9), "NSEW")
    k.on("painted").up(3.22, 5.48, 0.62, 4.18, 12.42, p["roof"].uv(0, 0, 2.2, 3.4))
    k.behind(ROOF, HIGH, PARA, (-2.10, 1.55, 2.38), [(2.20, 1.55, 1.25, 2.80), (4.45, 0.95, 1.45, 2.80)],
             [(x, 1.30, y, y + 1.80) for y in (5.10, 8.82) for x in (-3.90, -0.50, 2.90)], 4.25, -1.40, 4.01,
             left, (right[0], 4.22), VZ, 3.58, 2.48, (-8.20, (-2.10, 2.20, 2.50), 0.22), cheek=3.0)
    ct, sh = p["counter"], p["shelf"]
    k.island(3.93, 4.98, 1.08, -1.50, 7.10, ct.uv(), ct.uv(0, 0, 1.0, 1.0), ct.uv(0, 0.90, 2.1, 0.99))
    for z in (5.20, -1.20):
        k.island(-1.02, -0.18, 1.64, z - 2.20, z + 2.20, sh.uv(), sh.uv(0, 0, 0.85, 1.6), wood)
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30,), paint, shape, WALL, ("front", "brick"), HIGH, 12.05,
                "Main Street kit, painted: the lodge hall of 1908 with its copper window. `wall` takes the game's tint; outside "
                "2 surfaces, its room 1 in a part of its own (`inside`), one image painted by its script.",
                far={"roof": ROOF, "jut": 0.20, "lip": 0.2, "crest": [(CREST - 2.55, CREST + 2.55, 12.05, 12.52, -0.28, 0.05)]})
    M.pictures(BASE + "_painted", 30, 12.5, 12.0, ("front", "back", "in", -3.45))
