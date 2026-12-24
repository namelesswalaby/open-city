"""Main Street's shop front kit, painted: `kit_shopfront_wide_d`, the dark red one with the sandstone (12.00 m wide, two
storeys, cornice 8.95 m, its west crest 9.52 m).

1890s: pressed bricks laid tight, sandstone sills and hoods, two iron columns at the way in, amber lights over the shop
windows and a bracketed tin cornice. Its flaw: a length of that cornice blew down, and somebody closed the hole with
plain galvanised sheet and never painted it.

Run with:  python3 art/build.py kit_shopfront_wide_d_painted
Writes kit_shopfront_wide_d_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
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

BASE = "kit_shopfront_wide_d"
WALL = "#70352f"
TRIM, LIT, DARK = "#2a4a3e", "#8fb09c", "#10201a"
DOOR = "#6a2a20"
SAND = "#d2b98f"
W0, E0, ROOF, HIGH, PARA, TOP = -6.0, 6.0, 8.33, 8.55, 9.05, 9.52
CREST = -2.07
WINS = ((-5.12, 1.04, 5.15, 7.35), (-2.82, 1.22, 5.15, 7.45), (-1.32, 1.22, 5.15, 7.45), (1.30, 1.40, 5.15, 7.45), (3.98, 1.56, 5.15, 7.45))
PIL = ((-5.82, 0.36), (-4.20, 0.34), (-0.10, 0.36), (2.64, 0.36), (5.74, 0.52))
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": "#c9b48a", "prism": ("#d9962e", "#f0b84a", "#c8802a", "#e8cf86"),
        "scene": {"shade": "#8a3a2a", "wall": "#4b3a2c", "glow": "#a2743c", "cloth": "#3f5f52"}}
TIGHT = dict(tone="#d8d0c8", joint="#b5a89e", tints=("#cbbfb4", "#e6ded4", "#c2b2a6", "#d6c4b4"), gap=0.010, chance=0.35, vary=0.035, long=0.27, high=0.09)


def wall(r):
    """The brick over the shop and its piers: two stone bands, a row of little arches under the cornice, a woven crest."""
    M.brick(r, **TIGHT)
    r.mottle(1.8, 1.4, 0.08, warm=False)
    r.at(W0, 0.08)
    dark = "#7a6a62"
    for y in (5.98, 6.96):                                   # moulded courses between the windows
        r.shade(r.box(W0, y, E0, y + 0.18) * (np.abs(((r.X / 0.18) % 1) - 0.5) * 2 > ((r.Y - y) / 0.18)), dark, 0.75)
        r.light(r.box(W0, y + 0.18, E0, y + 0.21), "#ffffff", 0.4)
    q = r.box(W0, 7.86, E0, 8.34)                            # the row of arches
    u = (r.X % 0.36) - 0.18
    hole = q * ((np.abs(u) < 0.12) & (r.Y < 8.10 + np.sqrt(np.clip(0.0144 - u * u, 0, 1))))
    r.shade(hole, "#4a3a34", 0.7)
    r.light(q * (np.abs(u) > 0.13) * (np.abs(u) < 0.155) * (r.Y < 8.12), "#ffffff", 0.45)
    for x, w, y0, y1 in WINS:
        r.shade(r.box(x - w / 2, y0 - 0.38, x + w / 2, y0 - 0.16, soft=0.06), "#5a4a42", 0.45)
        M.run_off(r, x - w / 2, x + w / 2, y0 - 0.16, n=5, long=(0.15, 0.40), a=(0.3, 0.6))
        r.shade(r.box(x - w / 2 - 0.05, y1 + 0.24, x + w / 2 + 0.05, y1 + 0.32, soft=0.04), "#5a4a42", 0.4)
    q = r.box(CREST - 2.1, 8.95, CREST + 2.1, 9.46)          # the crest: bricks on the slant
    r.shade(q * (((r.X + (r.Y - 9.0) * np.sign(r.X - CREST)) / 0.22) % 1 < 0.35), dark, 0.6)
    M.run_off(r, 1.6, 3.1, 8.38, n=6, long=(0.5, 1.9), a=(0.35, 0.6), colour="#6d4a34")       # what the mended cornice lets through
    r.shade(r.noise(0.9, 1.8, 3) ** 2, "#6a5850", 0.34)
    r.shade(ramp(r.Y, 7.7, 8.4), "#5a4a42", 0.35)
    r.shade(r.box(W0, 4.5, E0, 4.85) * (1 - ramp(r.Y, 4.5, 4.85)), "#5a4a42", 0.35)
    r.shade(1 - ramp(r.Y, 0.08, 0.6), "#5a4836", 0.5)


def cornice(r):
    """Pressed tin, 12.00 x 0.67 m: panels between the brackets, a row of eggs, and the length that was mended."""
    r.fill(TRIM)
    r.mottle(0.6, 0.25, 0.10)
    for k in range(12):
        a = 0.36 + 0.94 * k + 0.12
        r.raised(a, 0.04, a + 0.70, 0.25, 0.025, sunk=True, lit=LIT, dark=DARK, a=0.6)
        for s in (-1, 1):
            r.fill(mix(TRIM, LIT, 0.5), r.oval(a + 0.35 + s * 0.17, 0.145, 0.12, 0.05) - r.oval(a + 0.35 + s * 0.17, 0.145, 0.08, 0.025) > 0)
        r.fill("#d0b26a", r.oval(a + 0.35, 0.145, 0.05, 0.05))
    r.shade(r.box(0, 0.27, 12, 0.32), DARK, 0.8)
    for k in range(96):
        r.fill(mix(TRIM, LIT, 0.45), r.oval(0.0625 + 0.125 * k, 0.40, 0.040, 0.05))
    r.shade(r.box(0, 0.46, 12, 0.49), DARK, 0.6)
    r.fill(LIT, r.box(0, 0.59, 12, 0.67), 0.55)
    r.chips("#a9b0aa", much=0.76, size=0.12)
    for _ in range(14):
        r.drip(r.rng.uniform(0.2, 11.8), 0.62, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.03, 0.08), "#4a2f20", r.rng.uniform(0.25, 0.55))
    a, b = 7.62, 9.12                                        # galvanised sheet, lapped and nailed
    r.fill("#a9b0b0", r.box(a, 0.0, b, 0.67))
    r.shade(r.box(a, 0, b, 0.67) * (r.noise(0.16, 0.16, 2) > 0.6), "#7f898c", 0.5)
    r.light(r.box(a, 0, b, 0.67) * (r.noise(0.12, 0.12, 2) > 0.66), "#dfe6e6", 0.5)
    for x in (a, (a + b) / 2, b):
        r.shade(r.box(x - 0.02, 0, x + 0.02, 0.67), "#3a4244", 0.7)
        for k in range(6):
            r.fill("#4a4f50", r.oval(x + 0.05, 0.06 + 0.11 * k, 0.014, 0.014))
    r.shade(r.box(a, 0.29, b, 0.33), "#3a4244", 0.6)
    for x in (a + 0.02, b - 0.02):
        r.drip(x, 0.6, 0.6, 0.07, "#8a4a26", 0.8)


def post(r):
    """An iron column's face, 0.22 x 3.24 m."""
    M.column(r, TRIM, LIT, DARK, "#d0a84c")


def over(r):
    """The light over the doors: amber glass in five lights."""
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    n = 5
    for k in range(n):
        a, b = 0.12 + 0.40 * k, 0.46 + 0.40 * k
        q = r.box(a, 0.22, b, 1.0)
        r.fill(("#c8802a", "#e8b04a", "#d9962e")[k % 3], q)
        r.shade(q * (0.5 + 0.5 * np.sin(r.Y * 70)), DARK, 0.35)
        r.light(q * r.line(a, 0.3, b, 0.9, 0.09), "#ffffff", 0.35)
    r.raised(0, 0, r.mw, 0.16, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.4, a=0.5)


def paint():
    a = M.Atlas(512, seed=1893)
    a.add("brick", (512, 80), (12.96, 2.07), lambda r: M.side_wall(r, **TIGHT), wrap=True)
    a.whole("front", 40, W0, 0.08, E0, TOP, wall)
    look = dict(bulk=0.68, glass=2.92, head=3.04, transom="prism")
    a.add("shop1", None, (4.44, 3.55), lambda r: M.display(r, LOOK, "drape", bars=(0.60,), **look), at=(-4.24, 0.08))
    a.add("shop2", None, (3.04, 3.55), lambda r: M.display(r, LOOK, "cafe", bars=(), **look), at=(2.40, 0.08))
    a.add("over", None, (2.20, 1.13), over, at=(0.20, 2.50))
    a.add("leaf", None, (0.94, 2.42), lambda r: M.leaf(r, DOOR, panels=2, glass=(0.42, 0.93)), at=(0.24, 0.08))
    a.add("stair", None, (1.00, 3.55), lambda r: M.stair_door(r, DOOR, TRIM, "#d08a5c", "#280e0a", high=2.32), at=(-5.62, 0.08))
    up = dict(side=0.06)
    a.add("up1", None, (1.04, 2.20), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("curtain",), seed=0.6, **up), at=(-5.64, 5.15), label="window on the stairs")
    a.add("up2", None, (1.22, 2.30), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller46",), seed=1.7, **up), at=(-3.43, 5.15), label="window")
    a.add("up3", None, (1.22, 2.30), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller24+plant",), seed=2.9, warm=0.2, **up), at=(-1.93, 5.15), label="window")
    a.add("up4", None, (1.40, 2.30), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("slats",), seed=4.4, **up), at=(0.60, 5.15), label="window")
    a.add("up5", None, (1.56, 2.30), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(2, 1), dress=("curtain+lamp",), seed=5.8, warm=0.15, **up), at=(3.20, 5.15), label="window")
    a.add("beam", None, (12.0, 0.71), lambda r: (r.fill(TRIM), r.mottle(0.9, 0.3, 0.08), r.fill(LIT, r.box(0, 0.20, 12, 0.225), 0.5), r.shade(ramp(r.Y, 0.45, 0.71), INK, 0.35)), at=(W0, 3.63), label="beam over the shop")
    a.add("sign", None, (9.80, 0.48), lambda r: M.board(r, "#23382f", "#d9b45c"), at=(-4.30, 3.86))
    a.add("course", None, (12.0, 0.26), lambda r: M.stone(r, SAND, block=0.9, joint="#8a6c48", stains=0.5), at=(W0, 4.34), label="stone course")
    a.add("cornice", None, (12.0, 0.67), cornice, at=(W0, 8.38))
    a.add("post", (16, 150), (0.22, 3.24), post, label="iron column")
    M.indoors(a, 4.03, "#dcc48e", "#5a3f2c", first="food")
    a.add("rear", (46, 54), (1.35, 1.55), M.rear_window)
    a.add("roof", (76, 76), (6.0, 6.0), M.roof)
    a.add("floor", (76, 57), (3.0, 2.25), M.boards)
    a.add("shelf", (78, 40), (2.6, 1.4), lambda r: M.shelf_unit(r, "#7a5638"))
    a.add("counter", (64, 32), (2.1, 1.0), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("tiles", (76, 50), (2.2, 1.45), M.mosaic, label="tiles in the doorway")
    a.add("inwin", (70, 72), (3.6, 3.54), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (36, 36), (1.0, 1.0), lambda r: M.stone(r, SAND))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6d4a2c"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 12.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, front, cream, trim, wood = p["brick"], p["front"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.0)
    VZ, G = S - 1.40, S - 0.10
    left, right = (-4.24, 0.20), (2.40, 5.44)
    # --- the street
    k.on("wall").posts(front, ((W, -5.62), (-4.62, -4.24), (5.44, E)), 3.63, W0)
    k.entry(left, right, VZ, G, 3.63, 2.50, p["shop1"], p["shop2"], trim, over=p["over"].uv(), step="tiles")
    for x in (0.40, 2.20):
        k.door_leaf(x, VZ - 0.94, VZ - 0.04, 0.10, 2.48, p["leaf"].uv(), edge=wood)
    k.south(-5.62, -4.62, 0.08, 3.63, S - 0.13, p["stair"].uv())
    k.small = k.thin = True
    for x in (0.20, 2.40):                                   # iron columns on stone feet
        k.box(x - 0.14, x + 0.14, 0.08, 0.40, S - 0.26, S + 0.01, cream, "SUEW")
        k.box(x - 0.11, x + 0.11, 0.40, 3.63, S - 0.23, S - 0.01, p["post"].uv(), "SEW")
    for x, w in ((-5.81, 0.38), (-4.43, 0.38), (5.72, 0.56)):          # the piers' stone feet, and quoins on the wide one
        k.box(x - w / 2, x + w / 2, 0.08, 0.72, S, S + 0.04, cream, "SUEW")
    for y in (1.05, 1.90, 2.75):
        k.box(5.46, E, y, y + 0.34, S, S + 0.05, cream, "SUDW")
    k.small = k.thin = False
    k.south(W, E, 3.63, 4.34, S + 0.03, p["beam"].uv())
    k.down(W, E, S - 0.13, S + 0.03, 3.63, trim, tint=0.7)
    k.box(-4.30, 5.50, 3.86, 4.34, S + 0.03, S + 0.10, p["sign"].uv(), "SDEW", uvs={"E": trim, "W": trim, "D": trim})
    k.box(W, E, 4.34, 4.60, S, S + 0.17, cream, "SUDEW", uvs={"S": p["course"].uv()})
    # --- upstairs
    k.on("wall").facade(front, W, E, 4.60, 8.38, S, WINS, ox=W0, oy=0.08, cut_y=(6.3,))
    for i, (x, w, y0, y1) in enumerate(WINS):
        k.window(p["up%d" % (i + 1)].uv(), x, w, y0, y1, S, back=0.14, reveal=side, sill=cream, over=0.10, out=0.14, high=0.16)
    k.small = k.thin = True
    k.on("painted").box(-3.57, -0.57, 7.45, 7.71, S, S + 0.17, cream, "SUDEW")               # one hood for the two, a little column between
    k.box(-2.26, -1.88, 7.45, 7.82, S + 0.17, S + 0.22, cream, "SUDEW")
    k.box(-2.21, -1.93, 5.15, 7.45, S, S + 0.11, cream, "SEW")
    for x, w, y in ((-5.12, 1.04, 7.35), (1.30, 1.40, 7.45), (3.98, 1.56, 7.45)):
        k.box(x - w / 2 - 0.12, x + w / 2 + 0.12, y, y + 0.22, S, S + 0.16, cream, "SUDEW")
        k.box(x - 0.14, x + 0.14, y, y + 0.33, S + 0.16, S + 0.20, cream, "SUDEW")
    for x, w in PIL:
        k.on("wall").box(x - w / 2, x + w / 2, 4.60, 8.38, S, S + 0.09, front.uv(x - w / 2 - W0, 4.52, x + w / 2 - W0, 8.30), "SEW", uvs={"E": side, "W": side})
    k.small = k.thin = False
    # --- cornice, brackets, crest
    c = p["cornice"]
    k.on("painted").box(W, E, 8.38, 8.66, S, S + 0.14, trim, "SDEW", uvs={"S": c.uv(0, 0, 12.0, 0.28)})
    k.box(W, E, 8.66, 9.05, S, S + 0.48, trim, "SDEW", uvs={"S": c.uv(0, 0.28, 12.0, 0.67)})
    k.up(W, E, S - 0.30, S + 0.48, 9.05, p["roof"].uv(0, 0, 6, 0.8))
    for i in range(13):
        x = -5.64 + 0.94 * i
        if 1.62 < x < 3.12:                                  # gone with the piece that blew down
            continue
        k.box(x - 0.07, x + 0.07, 8.40, 8.66, S + 0.14, S + 0.34, trim, "SDEW")
    a, z = CREST - 2.10, CREST + 2.10
    k.on("wall").south(a, z, 9.05, 9.43, S + 0.12, front.uv(a - W0, 8.97, z - W0, 9.35))
    k.north(a, z, 9.05, 9.43, S - 0.22, b.uv(0, 0.1, 4.2, 0.48))
    for x, f in ((a, k.west), (z, k.east)):
        f(S - 0.22, S + 0.12, 9.05, 9.43, x, side)
    k.on("painted").box(a - 0.08, z + 0.08, 9.43, 9.53, S - 0.25, S + 0.17, cream, "SNUDEW")
    # --- the rest
    k.on_roof(2.30, 4.20, ROOF, 9.15, -4.80, -2.40, b.uv(0, 0, 2.4, 0.86), p["roof"].uv(0, 0, 2, 2))
    k.on_roof(4.79, 5.51, ROOF, 9.50, -9.86, -9.14, side, cream)
    k.behind(ROOF, HIGH, PARA, (-1.60, 1.55, 2.38), [(2.65, 1.50, 1.25, 2.85), (-4.30, 1.05, 1.40, 2.85)],
             [(-4.10, 1.25, 5.20, 7.10), (-0.85, 1.35, 5.20, 7.10), (3.15, 1.45, 5.20, 7.10)], 4.35, -2.30, 4.11,
             left, right, VZ, 3.63, 2.50, (-8.40, (-1.40, 2.20, 2.50), 0.22), cheek=3.2)
    ct, sh = p["counter"], p["shelf"]
    k.island(-5.08, -4.03, 1.12, -1.60, 6.60, ct.uv(), ct.uv(0, 0, 1.0, 1.0), ct.uv(0, 0.90, 2.1, 0.99))
    k.island(-2.80, -1.00, 1.00, 5.25, 6.35, sh.uv(0, 0, 1.8, 1.4), sh.uv(0, 0, 1.1, 1.4), wood)
    k.island(4.40, 5.10, 2.00, -2.40, 5.20, sh.uv(), sh.uv(0, 0, 0.7, 1.4), wood)
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30,), paint, shape, WALL, ("front", "brick"), HIGH, 9.05,
                "Main Street kit, painted: the dark red brick and sandstone front of the 1890s. `wall` takes the game's tint; outside "
                "2 surfaces, its room 1 in a part of its own (`inside`), one image painted by its script.",
                far={"roof": ROOF, "jut": 0.48, "lip": 0.35, "crest": [(CREST - 2.1, CREST + 2.1, 9.05, 9.53, -0.22, 0.12)]})
    M.pictures(BASE + "_painted", 30, 9.5, 12.0, ("front", "back", "in", 1.30))
