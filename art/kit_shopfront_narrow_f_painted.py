"""Main Street's shop front kit, painted: `kit_shopfront_narrow_f`, the black glass front (7.50 m wide, two storeys, coping
8.22 m, its pylon 8.52 m).

1936: sheets of black structural glass with steel strips, glass blocks over the window, speckled buff brick and long steel
casements upstairs, a coping of green glazed tile. Its flaw: nobody makes that glass any more, so the sheet that broke was
replaced with plywood painted nearly the right black.

Run with:  python3 art/build.py kit_shopfront_narrow_f_painted
Writes kit_shopfront_narrow_f_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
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

BASE = "kit_shopfront_narrow_f"
WALL = "#cdb48e"
STEEL, SLIT, SDARK = "#8f999d", "#e6edee", "#343b3f"
BLACK, SHEEN = "#1b2024", "#7f97a0"
GREEN, GLIT, GDARK = "#3f7257", "#a9d6b6", "#16301f"
FRAME, FLIT, FDARK = "#46605a", "#a8bdb4", "#18221f"
DOOR = "#8d3626"
STONE = "#d6cdb8"
W0, E0, ROOF, HIGH, PARA, TOP = -3.75, 3.75, 7.72, 7.85, 8.12, 8.52    # ROOF: the slab's top, where its solid is (the old model's ROOF_Y is its middle)
FOOT, PYLON = 4.08, -2.18
F2 = ((-2.18, 1.24, 4.78, 6.62), (1.10, 2.92, 4.78, 6.62))
LOOK = {"trim": STEEL, "lit": SLIT, "dark": SDARK, "post": 0.05,
        "scene": {"shade": "#4d8a72", "wall": "#4b463e", "glow": "#a88752", "cloth": "#a4543a"}}


def black(r, x0, y0, x1, y1, wide=0.62, high=0.62):
    """Black glass in sheets, the sky and the street lying across it, a hair of putty between them."""
    q = r.box(x0, y0, x1, y1)
    r.fill(BLACK, q)
    n, m = max(1, round((x1 - x0) / wide)), max(1, round((y1 - y0) / high))
    u, v = (r.X - x0) / (x1 - x0) * n, (r.Y - y0) / (y1 - y0) * m
    tilt = np.sin(np.floor(u) * 2.7 + np.floor(v) * 1.9)                         # every sheet hangs a shade differently
    r.light(q * ramp(v % 1.0, 0.35, 1.0) * (0.55 + 0.35 * tilt), SHEEN, 0.42)
    s = (r.X - x0) + (r.Y - y0) * 0.55
    for a, b, al in ((0.55, 0.10, 0.34), (0.80, 0.03, 0.30), (2.3, 0.16, 0.26)):
        r.light(q * np.clip(1 - np.abs(s - a - 0.05 * tilt) / b, 0, 1) ** 0.7, "#cfe0e0", al)
    r.fill("#59656a", q * (((u % 1.0) < 0.018 * n / (x1 - x0)) * (np.floor(u) > 0) + ((v % 1.0) < 0.018 * m / (y1 - y0)) * (np.floor(v) > 0) > 0), 0.8)
    r.shade(r.box(x0, y0, x1, y0 + 0.16), "#8a7a62", 0.35)


def steel(r, x0, y0, x1, y1):
    r.fill(STEEL, r.box(x0, y0, x1, y1))
    r.fill(SLIT, r.box(x0, y0 + (y1 - y0) * 0.55, x1, y1), 0.85)
    r.shade(r.box(x0, y0 - 0.025, x1, y0), INK, 0.6)


def pier(r):
    """The west pier, 0.79 x 3.26: the odd sheet is the third one up."""
    black(r, 0, 0, r.mw, r.mh, wide=0.8, high=0.65)
    q = r.box(0.015, 1.965, r.mw - 0.015, 2.60)
    r.fill("#33383a", q)
    r.shade(q * r.noise(0.9, 0.035, 2), "#1d2122", 0.6)      # its grain
    r.fill("#a5814f", q * (r.noise(0.16, 0.05, 2) > 0.76) * (r.Y < 2.25), 0.85)
    r.fill("#a5814f", r.box(0.015, 1.965, r.mw - 0.015, 1.985), 0.8)
    r.light(r.box(0.015, 2.58, r.mw - 0.015, 2.60), "#ffffff", 0.3)
    for x in (0.08, 0.40, 0.71):
        for y in (2.03, 2.54):
            r.fill("#c9c2b0", r.oval(x, y, 0.018, 0.018))
            r.drip(x, y, 0.14, 0.02, "#8a4a2a", 0.6)
    for y in (0.87, 1.07, 1.27):
        steel(r, 0, y, r.mw, y + 0.05)


def cheek(r):
    black(r, 0, 0, r.mw, r.mh, wide=0.55, high=0.65)
    for y in (0.87, 1.07, 1.27):
        steel(r, 0, y, r.mw, y + 0.05)
    r.gloom(0, 0, r.mw, r.mh, side=0.1, head=0.5, a=0.4)


def shop(r):
    """The counter window: black glass under it, glass blocks over it."""
    M.display(r, LOOK, "modern", bulk=0.56, glass=2.76, head=2.86, bars=(0.675,), transom="plain")
    black(r, 0, 0, r.mw, 0.50, wide=0.76, high=0.5)
    steel(r, 0, 0.29, r.mw, 0.35)
    y0, y1 = 2.88, r.mh - 0.02
    q = r.box(0.03, y0, r.mw - 0.03, y1)
    n, m = round((r.mw - 0.06) / 0.19), 2
    u, v = ((r.X - 0.03) / (r.mw - 0.06) * n), (r.Y - y0) / (y1 - y0) * m
    r.fill("#a9c3bd", q)
    r.fill("#c9d8c4", q * ((np.floor(u) * 1.7 + np.floor(v) * 2.3) % 3 < 1), 0.7)
    d = np.maximum(np.abs(u % 1 - 0.5), np.abs(v % 1 - 0.5))
    r.shade(q * ramp(d, 0.28, 0.36) * (d < 0.44), "#3b5a58", 0.55)
    r.light(q * (np.hypot(u % 1 - 0.36, v % 1 - 0.64) < 0.13), "#ffffff", 0.75)
    r.fill("#cfcabb", q * (d > 0.44))
    r.shade(ramp(r.Y, r.mh - 0.25, r.mh), "#18201e", 0.4)
    for f in (0.0, 0.675):
        x = 0.05 + (r.mw - 0.10) * f
        r.light(r.box(x - 0.03, y0, x + 0.03, y1), SLIT, 0.4)


def over(r):
    r.fill(STEEL)
    r.mottle(0.6, 0.3, 0.05)
    M.pane(r, 0.10, 0.22, r.mw - 0.10, 0.86, seed=1.9, warm=0.4)
    steel(r, 0, 0.02, r.mw, 0.18)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.45, a=0.5)


def wall(r):
    """Speckled buff brick with ribs up the pylon."""
    M.brick(r, tone="#dcd4c8", joint="#c6bcae", tints=("#b59a84", "#ece4d8", "#c9b6a2", "#a98a74"), chance=0.6, vary=0.05, long=0.24, high=0.075)
    r.mottle(1.5, 1.2, 0.07, warm=False)
    r.at(W0, FOOT)
    for x, w, y0, y1 in F2:
        r.fill("#f0eadc", r.box(x - w / 2 - 0.08, y1, x + w / 2 + 0.08, y1 + 0.14))              # a cast stone head
        r.shade(r.box(x - w / 2 - 0.08, y1 - 0.02, x + w / 2 + 0.08, y1 + 0.01), INK, 0.4)
        r.shade(r.box(x - w / 2 - 0.08, y1 + 0.14, x + w / 2 + 0.08, y1 + 0.16), INK, 0.3)
        r.shade(r.box(x - w / 2, y0 - 0.32, x + w / 2, y0 - 0.12, soft=0.06), "#5d4f40", 0.42)
        M.run_off(r, x - w / 2, x + w / 2, y0 - 0.12, n=6, long=(0.2, 0.55), a=(0.3, 0.55))
    for k in range(4):                                       # courses that stand out between the windows: speed
        y = 5.10 + 0.40 * k
        for a, b in ((-1.50, -0.42), (2.62, 3.75), (-3.75, -2.86)):
            r.shade(r.box(a, y - 0.03, b, y), INK, 0.45)
            r.light(r.box(a, y, b, y + 0.075), "#ffffff", 0.28)
    for x in (PYLON - 0.36, PYLON, PYLON + 0.36):
        q = r.box(x - 0.06, 6.95, x + 0.06, 8.40)
        r.fill("#f0eadc", q)
        r.shade(r.box(x + 0.06, 6.95, x + 0.11, 8.40), INK, 0.45)
        r.light(r.box(x - 0.06, 6.95, x - 0.035, 8.40), "#ffffff", 0.5)
    r.shade(r.noise(0.8, 1.6, 3) ** 2, "#7a6650", 0.34)
    r.shade(ramp(r.Y, 7.6, 8.15) * (1 - r.box(PYLON - 1.2, 7.5, PYLON + 1.2, 8.6)), "#5a4c40", 0.40)
    r.shade(1 - ramp(r.Y, FOOT, 4.4), "#5a4c40", 0.35)
    for _ in range(10):
        r.drip(r.rng.uniform(-3.6, 3.6), 8.1, r.rng.uniform(0.2, 0.7), 0.07, "#4c6a54", 0.35)


def tiles(r):
    """Green glazed coping, each tile a roll with a light along it."""
    r.fill(GREEN)
    u = r.X / 0.30
    r.fill(mix(GREEN, GLIT, 0.25), (np.floor(u) * 1.7) % 3 < 1, 0.7)
    r.light(r.box(0, r.mh * 0.55, r.mw, r.mh * 0.80), GLIT, 0.7)
    r.shade((u % 1.0) < 0.10, GDARK, 0.8)
    r.shade(r.box(0, 0, r.mw, r.mh * 0.2), GDARK, 0.5)


def paint():
    a = M.Atlas(512, seed=1936)
    a.add("brick", (512, 80), (12.8, 2.0), lambda r: M.side_wall(r, tone="#d6cbbd", tints=("#b8a28e", "#e2d8ca", "#c6b29c")), wrap=True)
    a.whole("front", 44, W0, FOOT, E0, TOP, wall)
    a.add("shop", (176, 150), (3.82, 3.26), shop, label="shop window")
    a.add("pier", (44, 150), (0.79, 3.26), pier, label="black glass pier")
    a.add("cheek", (50, 150), (1.10, 3.26), cheek, label="black glass beside the door")
    a.add("over", (70, 42), (1.56, 0.94), over, label="light over the door")
    a.add("leaf", (44, 106), (0.98, 2.32), lambda r: M.leaf(r, DOOR, lit="#d98a6a", dark="#2c0f0a", glass=(0.20, 0.92), brass="#d5dcdc"))
    a.add("stair", (38, 150), (0.78, 3.26), lambda r: M.stair_door(r, DOOR, STEEL, "#d98a6a", "#2c0f0a", brass="#d5dcdc", high=2.20))
    a.add("up1", (58, 86), (1.24, 1.84), lambda r: M.casement(r, FRAME, FLIT, FDARK, cols=3, rows=5, dress=("roller44+plant",), seed=1.2, vent=(1, 1, 1, 2)), label="steel window")
    a.add("up2", (134, 86), (2.92, 1.84), lambda r: M.casement(r, FRAME, FLIT, FDARK, cols=8, rows=5, dress=("slats", "curtain+lamp", "roller60"), seed=4.4, vent=(3, 1, 2, 2), warm=0.12, posts=(0.281, 0.719)), label="long steel window")
    a.add("fascia", (300, 24), (7.5, 0.56), lambda r: black(r, 0, 0, r.mw, r.mh, wide=0.94, high=0.56), label="black glass over the shop")
    a.add("sign", (228, 20), (5.70, 0.50), lambda r: M.board(r, "#2f5c4a", "#dfe6e2"))
    a.add("tile", (300, 10), (7.5, 0.25), tiles, label="green tile coping")
    a.add("steel", (40, 12), (2.0, 0.3), lambda r: (r.fill(STEEL), steel(r, 0, 0.0, r.mw, r.mh)))
    M.indoors(a, 3.63, "#cfd6c0", "#3f6a5c", first="food")
    a.add("rear", (46, 60), (1.35, 1.75), lambda r: M.rear_window(r, "#4a5a52"))
    a.add("roof", (72, 72), (6.0, 6.0), M.roof)
    a.add("floor", (72, 54), (3.0, 2.25), lambda r: M.checks(r, a="#d9d0bb", b="#5a7a6a"))
    a.add("shelf", (78, 52), (2.6, 1.80), lambda r: M.shelf_unit(r, "#7f6b52"))
    a.add("counter", (64, 32), (2.1, 1.0), lambda r: M.counter(r, "#4c6f60", "#c9cfca"))
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("tiles", (64, 50), (1.56, 1.20), lambda r: M.mosaic(r, field="#cfc9ba", line="#2c3336", dark="#3f7257"), label="tiles in the doorway")
    a.add("inwin", (70, 72), (3.82, 3.24), lambda r: M.street_glass(r, STEEL))
    a.add("cream", (36, 24), (1.0, 0.6), lambda r: M.stone(r, STONE))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6b5a48"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, front, stone, wood, st = p["brick"], p["front"], p["cream"].uv(), p["wood"].uv(), p["steel"].uv()
    side, glass = b.uv(0.0, 0.0, 0.3, 2.0), p["cheek"]
    VZ, G = S - 1.20, S - 0.10
    left, right = (-2.96, -2.96), (-1.40, 2.42)
    # --- the street
    k.on("painted").south(W, -2.96, 0.08, 3.34, S, p["pier"].uv())
    for x0, x1 in ((2.42, 2.68), (3.46, E)):
        k.south(x0, x1, 0.08, 3.34, S, glass.uv(0.05, 0, 0.05 + x1 - x0, 3.26))
    for x, f in ((-2.96, k.east), (2.42, k.west), (2.68, k.east), (3.46, k.west)):
        f(S - 0.13, S, 0.08, 3.34, x, glass.uv(0, 0, 0.13, 3.26), tint=0.8)
    k.entry(left, right, VZ, G, 3.34, 2.40, p["shop"], p["shop"], st, over=p["over"].uv(), step="tiles", cheek1=glass.uv())
    k.door_leaf(-2.86, VZ - 1.02, VZ - 0.04, 0.10, 2.38, p["leaf"].uv(), edge=wood)
    k.south(2.68, 3.46, 0.08, 3.34, S - 0.13, p["stair"].uv())
    k.box(W, E, 3.34, 3.43, S - 0.13, S + 0.16, st, "SUDEW")
    k.box(W, E, 3.43, 3.94, S, S + 0.06, p["fascia"].uv(), "SEW", uvs={q: glass.uv(0, 0, 0.1, 0.5) for q in "EW"})
    k.box(-3.10, 2.60, 3.45, 3.91, S + 0.06, S + 0.11, p["sign"].uv(), "SUEW", uvs={q: st for q in "UEW"})
    k.box(W, E, 3.94, FOOT, S, S + 0.14, stone, "SUDEW")
    k.small = True
    k.box(-3.15, -3.01, 3.50, 5.20, S + 0.02, S + 0.17, st, "SUDEW")            # the steel fin
    k.small = False
    # --- upstairs
    k.on("wall").facade(front, W, E, FOOT, PARA, S, F2, ox=W0, oy=FOOT)
    for w, (x, wide, y0, y1) in zip(("up1", "up2"), F2):
        k.window(p[w].uv(), x, wide, y0, y1, S, back=0.13, reveal=side, sill=stone, over=0.08, out=0.12, high=0.13)
    k.on("painted")
    a, z = PYLON - 1.20, PYLON + 1.20
    for x0, x1 in ((W, PYLON - 0.45), (PYLON + 0.45, E)):
        k.box(x0, x1, 7.35, 7.49, S, S + 0.11, stone, "SUDEW")
    k.on("wall").south(a, z, PARA, 8.44, S, front.uv(a - W0, PARA - FOOT, z - W0, 8.44 - FOOT))
    k.north(a, z, 8.22, 8.44, S - 0.19, b.uv(0, 0.1, 2.4, 0.32))
    for x, f in ((a, k.west), (z, k.east)):
        f(S - 0.19, S, 8.22, 8.44, x, side)
    k.on("painted")
    t = p["tile"]
    for x0, x1, y0, y1 in ((W, a, PARA, 8.22), (z, E, PARA, 8.22), (a - 0.06, z + 0.06, 8.44, 8.52)):
        uv = t.uv(x0 - W0 if x0 > W else 0, 0, x1 - W0, 0.25)
        k.box(x0, x1, y0, y1, S - 0.22, S + 0.14, uv, "SNUDEW", uvs={q: t.uv(0.05, 0, 0.35, 0.25) for q in "EW"})
    k.north(a, z, PARA, 8.22, S - 0.19, b.uv(0, 0.0, 2.4, 0.1))
    # --- the rest
    k.box(1.10, 2.40, ROOF, 8.40, -6.10, -4.70, st, "NSUEW")                    # the kitchen's fan
    k.small = True
    k.box(2.78, 3.12, 2.40, 7.80, N - 0.28, N, st, "NUDEW")
    k.small = False
    k.behind(ROOF, HIGH, PARA, (-1.25, 1.25, 2.32), [(1.75, 1.35, 1.35, 2.70)],
             [(-1.90, 1.20, 4.80, 6.55), (1.15, 1.50, 4.80, 6.55)], 3.95, -1.81, 3.71,
             left, right, VZ, 3.34, 2.40, (-8.20, (-1.20, 1.85, 2.42), 0.20), thick=0.28, tile=(2, 8), ceil=(2, 8), west=True)
    ct, sh = p["counter"], p["shelf"]
    k.island(2.02, 2.94, 1.08, -1.40, 7.00, ct.uv(), ct.uv(0, 0, 0.9, 1.0), ct.uv(0, 0.90, 2.1, 0.99))
    k.island(2.93, 3.43, 1.88, -5.90, -2.10, sh.uv(), sh.uv(0, 0, 0.5, 1.8), wood)
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30,), paint, shape, WALL, ("front", "brick"), HIGH, PARA,
                "Main Street kit, painted: the black glass front of 1936. `wall` takes the game's tint; outside 2 surfaces, its room "
                "1 in a part of its own (`inside`), one image painted by its script.",
                far={"jut": 0.14, "lip": 0.2, "crest": [(PYLON - 1.20, PYLON + 1.20, PARA, 8.52, -0.19, 0.05)]})
    M.pictures(BASE + "_painted", 30, 8.5, 7.5, ("front", "back", "in", -2.18))
