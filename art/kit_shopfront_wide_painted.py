"""Main Street's shop front kit, painted: `kit_shopfront_wide`, the buff one (12.00 m wide, three storeys, cornice 12.50 m).

1903, ochre brick laid with bands and diamonds of dark headers, limestone sills, a navy tin cornice and a stepped crest.
Offices on the second floor, rooms on the third. Its flaw: one window on the third floor was bricked up, in bricks that
do not match. Drops into the old model's place: same outside, doors, floor and solid.

Run with:  python3 art/build.py kit_shopfront_wide_painted
Writes kit_shopfront_wide_painted, _20_painted and _25_painted, a _far of each, their records, the image and two
pictures. The three depths have their windows dressed differently. Brushes and shared shape: art/lib/oc_painter_main.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import FL, INK, STAIN, flip, mix, ramp

BASE = "kit_shopfront_wide"
WALL = "#b58a5e"
TRIM, LIT, DARK = "#2c4257", "#8097ab", "#121d29"
DOOR = "#6b3128"
LIME = "#ddd5c2"
W0, FRONT0, ROOF, HIGH, PARA = -6.0, 4.44, 11.30, 11.80, 12.50
XS = (-4.20, -1.40, 1.40, 4.20)
PIL = (-5.72, -2.80, 0.0, 2.80, 5.72)
SHUT = 1                                                     # the third floor's window that was bricked up
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "tile": "#40617a", "tile2": "#d9cfb4", "tiles": ("#4c7088", "#36566e"), "grout": "#b9b7ab",
        "prism": ("#c39a4c", "#d9b566", "#a98a50", "#8fa79a"), "scene": {"shade": "#33506a", "wall": "#4a3c30", "glow": "#93693c", "cloth": "#4d5f58"}}
BRICKS = dict(tone="#dcd6cb", tints=("#c9bfb1", "#ebe5da", "#d3cabb", "#bfb4a5"), high=0.107)


def wall(r):
    """The brick over the shop, 12 x 7.5 m from 4.44."""
    M.brick(r, chance=0.4, **dict(BRICKS, tone="#e6e0d6"))
    r.mottle(1.6, 1.3, 0.08, warm=False)
    r.at(W0, FRONT0)
    dark = "#8d7f74"
    for y in (4.72, 5.05, 7.00, 8.12, 8.55, 10.45, 11.10, 11.32):          # bands of dark headers
        r.shade(r.box(-6, y, 6, y + 0.107) * (0.75 + 0.25 * np.sign(np.sin(r.X * 39))), dark, 0.75)
    for i, x in enumerate(XS):                               # a diamond in each spandrel, bricks on end over each window
        d = np.abs(np.floor((r.X - x) / 0.08) * 0.08 + 0.04) + np.abs(np.floor((r.Y - 7.52) / 0.107) * 0.107 + 0.05) * 1.1
        r.shade(((d < 0.32) & (d > 0.18)).astype(np.float32), dark, 0.9)
        r.shade((d < 0.09).astype(np.float32), dark, 0.9)
        for y0, y1 in ((5.05, 7.00), (8.55, 10.45)):
            q = r.box(x - 0.92, y1 + 0.18, x + 0.92, y1 + 0.42)
            r.shade(q * ((r.X - x + 0.92) % 0.107 < 0.022), "#6d5a50", 0.6)
            r.shade(r.box(x - 0.88, y0 - 0.32, x + 0.88, y0 - 0.12, soft=0.06), "#6d5a50", 0.42)
            M.run_off(r, x - 0.88, x + 0.88, y0 - 0.12, n=5, long=(0.4, 0.9), a=(0.25, 0.55))
    x = XS[SHUT]
    M.patch(r, x - 0.775, 8.55, x + 0.775, 10.45, tone="#c39a86", tints=("#b48672", "#d0ab99", "#ab7d6a"), high=0.107)
    M.run_off(r, x - 0.6, x + 0.6, 10.45, n=3, long=(0.5, 1.2), a=(0.2, 0.4))
    r.gloom(x - 0.775, 8.55, x + 0.775, 10.45, side=0.10, head=0.22, a=0.45)
    r.shade(ramp(r.Y, 11.0, 12.0), "#6d5a50", 0.4)
    r.shade(r.noise(0.9, 2.0, 3) ** 2, "#8a7468", 0.18)


def cornice(r):
    """Pressed tin, 12 m: a frieze with swags pressed in it below, egg and dart and the gutter above."""
    r.fill(TRIM)
    r.mottle(0.8, 0.3, 0.08)
    for k in range(14):
        a = 0.40 + 0.80 * k + 0.12
        r.raised(a, 0.05, a + 0.56, 0.31, 0.025, sunk=True, lit=LIT, dark=DARK, a=0.55)
        for u in np.linspace(0, 1, 9):
            r.fill(mix(TRIM, LIT, 0.55), r.oval(a + 0.08 + 0.40 * u, 0.24 - 0.40 * (u - u * u), 0.030, 0.026))
    r.shade(r.box(0, 0.32, 12, 0.38), DARK, 0.8)
    for k in range(80):
        r.fill(mix(TRIM, LIT, 0.5), r.oval(0.075 + 0.15 * k, 0.49, 0.045, 0.05))
    r.shade(r.box(0, 0.54, 12, 0.57), DARK, 0.6)
    r.fill(LIT, r.box(0, 0.70, 12, 0.80), 0.55)
    r.chips("#97a0a4", r.Y > 0.40, much=0.78, size=0.12)
    r.fill("#8a4a2a", (r.noise(0.18, 0.08, 2) > 0.81) * (r.Y > 0.40), 0.7)
    for _ in range(16):
        r.drip(r.rng.uniform(0.2, 11.8), 0.74, r.rng.uniform(0.2, 0.6), r.rng.uniform(0.03, 0.08), "#4a2f20", r.rng.uniform(0.25, 0.55))


def stocked(r):
    """The back wall of the shop as the street sees it, 3 x 3.92 m: a dresser full to the top, lit from over it."""
    wood = "#6b4a2e"
    r.fill("#dcc48c")
    r.fill(M.mix(wood, "#000000", 0.45), r.box(0.06, 0, 2.94, 3.02))
    for k, y in enumerate((0.95, 1.38, 1.80, 2.20, 2.58)):
        M.goods(r, y, 0.12, 2.88, wood, M.MUTED + ("#d9b24a", "#c9523a", "#e4dcc6"), 0.18, 0.34, thin=(0.09, 0.24), fade=0.0)
        r.fill(M.mix(wood, "#ffffff", 0.22), r.box(0.06, y - 0.05, 2.94, y))
        r.shade(r.box(0.06, y - 0.13, 2.94, y - 0.05), INK, 0.45)
    for x in (0.06, 1.46, 2.86):
        r.fill(M.mix(wood, "#ffffff", 0.10), r.box(x, 0, x + 0.08, 3.02))
    r.fill(wood, r.box(0.06, 0, 2.94, 0.90))
    for k in range(4):
        r.raised(0.14 + 0.70 * k, 0.12, 0.76 + 0.70 * k, 0.80, 0.045, sunk=True, lit="#d9ab74", dark="#24120a")
        r.fill("#dcb054", r.oval(0.45 + 0.70 * k, 0.68, 0.035, 0.035))
    r.fill(M.mix(wood, "#ffffff", 0.25), r.box(0.0, 2.98, 3.0, 3.10))
    r.light(r.oval(1.5, 2.6, 1.7, 1.5, 0.9), "#ffd99a", 0.42)


def lit_tin(r):
    """The pressed-tin ceiling with a globe hung on it, alight."""
    M.ceiling(r, colour="#d2bf94")
    c = r.mw / 2
    r.light(r.oval(c, c, 1.2, 1.2, 0.95), "#ffe2a0", 0.95)
    r.shade(r.oval(c, c, 0.40, 0.40) - r.oval(c, c, 0.36, 0.36) > 0.5, "#8a6a34", 0.8)
    r.fill("#fffdf0", r.oval(c, c, 0.34, 0.34, 0.12))


def goods_for_show(a):
    """What stands on the two sills: nothing that says a trade."""
    def cartons(r):
        r.fill("#3a2c22")
        for x0, y0, x1, y1, c, t in ((0.0, 0.0, 0.40, 0.30, "#a5835a", "#c9523a"), (0.40, 0.0, 0.80, 0.26, "#4d6f6b", "#e4dcc6"), (0.05, 0.30, 0.43, 0.54, "#d8c79c", "#4d6f6b"), (0.43, 0.26, 0.76, 0.54, "#9c3a28", "#d9b24a")):
            r.fill(c, r.box(x0, y0, x1, y1))
            r.raised(x0, y0, x1, y1, 0.025, a=0.5)
            r.fill(t, r.box((x0 + x1) / 2 - 0.025, y0, (x0 + x1) / 2 + 0.025, y1))

    def jars(r):
        r.fill("#6b4a2e")
        r.raised(0, 0, r.mw, 0.12, 0.02)
        r.fill("#2c2018", r.box(0.03, 0.12, r.mw - 0.03, r.mh))
        for k in range(6):
            x, c = 0.10 + 0.148 * k, ("#c9973f", "#7fa3a6", "#a8553c", "#e4dcc6", "#7a7f3a", "#c9973f")[k]
            r.fill(c, r.box(x - 0.055, 0.12, x + 0.055, 0.33) + r.oval(x, 0.33, 0.055, 0.03) > 0)
            r.fill("#b9b2a2", r.box(x - 0.042, 0.34, x + 0.042, 0.385))
            r.light(r.box(x - 0.040, 0.14, x - 0.018, 0.32), "#ffffff", 0.5)

    def blankets(r):
        for k, c in enumerate(("#4c6a80", "#d8c79c", "#9c3a28", "#7a7f3a")):
            r.fill(c, r.box(0, 0.105 * k, r.mw, 0.105 * (k + 1)))
            r.fill("#efe6cf", r.box(0.12, 0.105 * k, 0.17, 0.105 * (k + 1)) + r.box(r.mw - 0.17, 0.105 * k, r.mw - 0.12, 0.105 * (k + 1)), 0.8)
            r.shade(r.box(0, 0.105 * k, r.mw, 0.105 * k + 0.025), INK, 0.5)
            r.light(r.box(0, 0.105 * k + 0.07, r.mw, 0.105 * k + 0.09), "#ffffff", 0.25)

    def picture(r):
        r.fill("#c79a44")
        r.raised(0, 0, r.mw, r.mh, 0.05)
        r.fill("#9fc0c4", r.box(0.06, 0.06, r.mw - 0.06, r.mh - 0.06))
        r.fill("#6d8a5a", r.box(0.06, 0.06, r.mw - 0.06, 0.24))
        r.fill("#53695a", r.oval(0.32, 0.27, 0.16, 0.09))
        r.fill("#efe2b4", r.oval(0.36, 0.40, 0.045, 0.045))
    for name, metres, brush, label in (("cartons", (0.80, 0.54), cartons, "goods boxes"), ("jars", (0.94, 0.40), jars, "goods jars"),
                                       ("blankets", (0.62, 0.42), blankets, "goods folded cloth"), ("picture", (0.50, 0.55), picture, "goods a picture")):
        a.add(name, tuple(round(q * 64) for q in metres), metres, brush, label=label)


def paint(glass=False):
    a = M.Atlas(512, seed=1903)
    if glass:
        for name, lo, high, label in (("foot", 0.0, 0.77, "foot of the shop window"), ("head", 2.90, 0.64, "small panes over the shop window")):
            a.add(name, (148, round(high * 40)), (3.72, high), lambda r, lo=lo: M.slice_of(r, (3.72, 3.54), lo, lambda t: M.display(t, LOOK, "slats", glass=2.90, head=3.02, base="tile", transom="prism")), label=label)
        a.add("over", (84, 48), (2.10, 1.16), over)
        a.add("stock", (120, 126), (3.0, 3.92), stocked, label="stocked back wall indoors")
        a.add("lamps", (52, 52), (2.4, 2.4), lit_tin, label="ceiling with a lamp")
        goods_for_show(a)
    else:
        displays(a)
    rest(a, glass)
    return a.paint(), a.sheet


def over(r):
    """The light over the doors, 2.10 x 1.16 m: four panes of ribbed glass and a rail."""
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(4):
        M.pane(r, 0.10 + 0.49 * k, 0.26, 0.53 + 0.49 * k, 0.98, seed=k * 1.3, warm=0.95)
    r.raised(0, 0.0, r.mw, 0.2, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.15, head=0.4, a=0.35)


def displays(a):
    a.add("shop1", (146, 146), (3.68, 3.54), lambda r: M.display(r, LOOK, "slats", glass=2.90, head=3.02, base="tile", transom="prism"))
    a.add("shop2", (146, 146), (3.70, 3.54), lambda r: M.display(r, LOOK, "steps", glass=2.90, head=3.02, base="tile", transom="prism"))


def rest(a, glass):
    a.add("brick", (512, 80), (12.8, 2.14), lambda r: M.side_wall(r, **BRICKS), wrap=True)
    a.add("front", (316, 196), (12.0, 7.5), wall)
    a.add("stair", (48, 146), (1.12, 3.54), lambda r: M.stair_door(r, DOOR, TRIM, "#c98d62", "#2a130d", high=2.34))
    a.add("leaf", (40, 100), (0.92, 2.36), lambda r: M.leaf(r, DOOR))
    up = dict(lites=(2, 1), twin=True, side=0.06)
    a.add("up1", (60, 74), (1.55, 1.95), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("slats", "slats"), seed=0.3, **up))
    a.add("up2", (60, 74), (1.55, 1.95), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller30+boxes", "roller62"), seed=2.0, **up))
    a.add("up3", (60, 74), (1.55, 1.95), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("curtain", "curtain+plant"), seed=4.1, warm=0.2, **up))
    a.add("up4", (60, 74), (1.55, 1.95), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller20+cooler", "roller44"), seed=6.0, **up))
    a.add("cornice", (316, 24), (12.0, 0.84), cornice)
    a.add("sign", (240, 12), (11.6, 0.44), lambda r: M.board(r, mix(TRIM, DARK, 0.2), "#c9b27a"))
    a.add("room", (134, 90), (5.88, 3.92), lambda r: M.room_wall(r, paint="#dcc48c" if glass else "#b9c0a8", wood="#7a5636" if glass else "#5e4a36"))
    a.add("rear", (50, 68), (1.30, 1.84), lambda r: M.rear_window(r))
    a.add("roof", (72, 72), (6.0, 6.0), M.roof)
    a.add("floor", (72, 54), (3.0, 2.25), M.boards)
    a.add("tin", (52, 52), (2.4, 2.4), lambda r: M.ceiling(r, colour="#d2bf94" if glass else "#d9d2c0"))
    a.add("shelf", (84, 58), (2.6, 1.7), M.shelf_unit)
    a.add("counter", (64, 30), (2.1, 0.96), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    if not glass:
        a.add("inwin", (76, 82), (3.6, 3.52), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (36, 36), (1.0, 1.0), lambda r: M.stone(r, LIME))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6d4a2c"))


Y0, Y1, POST = 0.85, 2.98, 0.06                              # the shop windows' glass: its foot, its top, the post each side


def on_show(k, p, z):
    """Four boxes on the two sills, 40 triangles."""
    k.on("room").small = True
    for name, x, w, h, d, top in (("cartons", -4.75, 0.80, 0.54, 0.22, 0.30), ("picture", -3.95, 0.50, 0.55, 0.05, 0.05), ("jars", 1.45, 0.94, 0.40, 0.20, 0.12), ("blankets", 3.30, 0.62, 0.42, 0.26, 0.10)):
        q = p[name]
        end = q.uv(0, 0, min(d, q.mw), q.mh)
        k.box(x - w / 2, x + w / 2, Y0, Y0 + h, z - 0.18 - d / 2, z - 0.18 + d / 2, q.uv(), "SNEWU", uvs={"E": end, "W": end, "U": q.uv(0, q.mh - top * 0.5, q.mw, q.mh)})
    k.small = False


def shape(sheet, p, name, deep, turn, glass=False):
    k = M.Front(sheet, p, name, deep, 12.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, cream, trim, wood = p["brick"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.0)
    VZ, G = S - 1.30, S - 0.09
    left, right = (-5.52, -1.80), (0.30, 4.04)
    # --- the street
    k.piers(((W, -5.52), (4.04, 4.46), (5.60, E)), 3.62)
    if glass:
        k.glass_entry(left, right, VZ, G, 3.62, 2.46, Y0, Y1, POST, (0.5,), p["foot"], p["head"], p["over"].uv(), trim)
    else:
        d1, d2 = (p["shop2"], p["shop1"]) if turn == 1 else (p["shop1"], p["shop2"])
        k.entry(left, right, VZ, G, 3.62, 2.46, d1, d2, trim, turned=(turn == 2, turn != 0))
    for x in (-1.71, 0.21):
        k.door_leaf(x, VZ - 0.98, VZ - 0.06, 0.10, 2.46, p["leaf"].uv(), edge=wood)
    k.south(4.46, 5.60, 0.08, 3.62, S - 0.12, p["stair"].uv())
    k.box(W, E, 3.62, 3.86, S - 0.12, S + 0.05, trim, "SDEW")
    k.south(W, E, 3.86, 4.30, S + 0.01, trim)
    k.box(-5.80, 5.80, 3.86, 4.29, S + 0.01, S + 0.04, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.30, 4.44, S, S + 0.08, cream, "SUDEW")
    # --- floors 2 and 3
    holes = [(x, 1.55, 5.05, 7.00) for x in XS] + [(x, 1.55, 8.55, 10.45) for i, x in enumerate(XS) if i != SHUT]
    k.on("wall").facade(p["front"], W, E, FRONT0, 11.94, S, holes, oy=FRONT0, cut_y=(7.8,))
    order = (((0, 3, 0, 1), (2, None, 1, 2)), ((1, 0, 0, 3), (1, None, 2, 2)), ((0, 1, 3, 0), (2, None, 2, 1)))[turn % 3]
    for f, (y0, y1) in enumerate(((5.05, 7.00), (8.55, 10.45))):
        for i, x in enumerate(XS):
            w = order[f][i]
            if w is None:                                    # bricked up: its sill and head stayed
                k.on("painted").small = True
                k.box(x - 0.875, x + 0.875, y0 - 0.12, y0, S, S + 0.11, cream, "SUDEW")
                k.box(x - 0.875, x + 0.875, y1, y1 + 0.20, S, S + 0.09, cream, "SUDEW")
                k.small = False
                continue
            uv = p["up%d" % (w + 1)].uv()
            k.window(flip(uv) if (i + f) % 2 else uv, x, 1.55, y0, y1, S, back=0.13, reveal=side, sill=cream, head=cream, out=0.11, high=0.12, hood=0.20)
    k.on("wall").small = True
    for i, x in enumerate(PIL):                              # brick pilasters
        x0, x1 = max(W, x - 0.24), min(E, x + 0.24)
        for y0, y1 in ((4.44, 6.58), (6.58, 7.76), (7.92, 10.06), (10.06, 11.80)):
            k.south(x0, x1, y0, y1, S + 0.09, b.uv(2.0 + i, 0, 2.0 + i + x1 - x0, y1 - y0))
            for xx, f in ((x0, k.west), (x1, k.east)):
                f(S, S + 0.09, y0, y1, xx, side, tint=0.8)
    k.small = False
    k.on("painted").box(W, E, 7.76, 7.92, S, S + 0.13, cream, "SUDEW")
    # --- cornice, brackets and crest
    c = p["cornice"]
    k.box(W, E, 11.80, 12.12, S, S + 0.17, trim, "SDEW", uvs={"S": c.uv(0, 0, 12.0, 0.36)})
    k.box(W, E, 12.12, 12.54, S, S + 0.57, trim, "SDEW", uvs={"S": c.uv(0, 0.38, 12.0, 0.84)})
    k.up(W, E, S - 0.30, S + 0.57, 12.54, p["roof"].uv(0, 0, 6, 0.8))
    for i in range(15):
        x = -5.60 + 0.80 * i
        k.box(x - 0.07, x + 0.07, 11.84, 12.12, S + 0.17, S + 0.36, trim, "SDEW")
    k.on("wall")
    k.south(-2.30, 2.30, 12.54, 13.08, S + 0.13, b.uv(1.0, 0.1, 5.6, 0.64))
    k.north(-2.30, 2.30, 12.54, 13.08, S - 0.25, b.uv(1.0, 0.1, 5.6, 0.64))
    for x, f in ((-2.30, k.west), (2.30, k.east)):
        f(S - 0.25, S + 0.13, 12.54, 13.08, x, side)
    k.on("painted").box(-2.45, 2.45, 13.08, 13.21, S - 0.28, S + 0.22, cream, "SNUDEW")
    # --- the sides, the roof, the alley
    k.party(HIGH, PARA, cheek=3.2, thick=0.30)
    k.top(ROOF, HIGH, PARA, thick=0.30)
    k.alley(HIGH, (-2.20, 1.60, 2.38), low=[(2.40, 1.50, 1.25, 2.75, "rear")], thick=0.30, floor2=4.3,
            up=[(x, 1.15, y, y + 1.70, "rear") for y in (5.10, 8.60) for x in (-3.60, 0.0, 3.60)])
    k.on("painted").door_leaf(-1.48, N + 0.32, N + 1.64, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-3.25, -1.15, 1.0))
    k.up(-3.0, -1.4, N, N + 0.30, FL, p["step"].uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.32, E - 0.32, 4.02, N + 0.30, S - 0.30
    k.room(x0, x1, top, z0, z1, tile=(3, 8), ceil=(4, 8), lamps="lamps" if glass else None)
    k.room_end(x0, x1, FL, top, z0, [(-2.20, 1.60, FL, 2.38), (2.40, 1.50, 1.25, 2.75)])
    k.south(1.65, 3.15, 1.25, 2.75, z0 - 0.02, p["rear"].uv())
    if glass:
        k.room_box = (x0, x1, 0.0, top, z0, G)
        k.glass_inside(left, right, VZ, z1, G, 3.62, top, 2.46, x0, x1, Y0, Y1, POST, (0.5,), wood, p["head"].uv(), trim, cream)
        on_show(k, p, G)
    else:
        k.entry_inside(left, right, VZ, z1, 3.62, top, 2.46, x0, x1)
    sh, ct = p["shelf"], p["counter"]
    k.island(3.35, 4.25, 1.04, -0.20, 6.20, ct.uv(), ct.uv(0, 0, 0.7, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    for x in (-3.20, 1.50):
        for z in (4.50, -2.50):
            k.island(x - 0.40, x + 0.40, 1.78, z - 2.60, z + 2.60, sh.uv(), sh.uv(0, 0, 0.8, 1.7), wood)
    for z in (-4.0, 2.0, 8.0):                               # iron columns down the middle
        k.box(-0.12, 0.12, 0.08, top, z - 0.12, z + 0.12, trim, "NSEW")
    k.partition(x0, x1, top, -8.0, (-1.60, 2.20, 2.48), thick=0.20, stock=p["stock"] if glass else None)
    return k


FAR = {"jut": 0.57, "lip": 0.25, "crest": [(-2.3, 2.3, 12.54, 13.2, -0.25, 0.2)]}


if __name__ == "__main__":
    M.build_set(BASE, (30, 25, 20), paint, shape, WALL, ("front", "brick"), HIGH, 12.54,
                "Main Street kit, painted: the buff three-storey front of 1903. `wall` takes the game's tint; outside 2 surfaces, "
                "its room 1 in a part of its own (`inside`), one 512 x 512 image painted by its script.",
                far=FAR)
    M.pictures(BASE + "_painted", 30, 13.2, 12.0, ("front", "back", "in", -0.75))
