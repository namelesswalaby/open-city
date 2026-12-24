"""Main Street's shop front kit, painted: `kit_shopfront_wide_c`, the tapestry-brick one (12.00 m wide, two storeys,
coping 8.57 m, its east crest 9.02 m).

1926: rough bricks of every red and brown laid like cloth, cast-stone caps cut in steps, steel windows of small panes, a
green tiled foot under the glass and a thin canopy hung on rods. Its flaw: something heavy once hit the pier by the door,
and it was laid again, to the height of a man, in bricks from somewhere else.

Run with:  python3 art/build.py kit_shopfront_wide_c_painted
Writes kit_shopfront_wide_c_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the image, its guide and layout, and two pictures.
Brushes and shared shape: art/lib/oc_painter_main.py. To repaint it by hand: art/hand/README.md.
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

BASE = "kit_shopfront_wide_c"
WALL = "#8b5140"
TRIM, LIT, DARK = "#33434a", "#8ea6ab", "#141c20"
DOOR = "#5a3526"
LIME = "#ddd5c3"
W0, E0, ROOF, HIGH, PARA, TOP = -6.0, 6.0, 8.03, 8.25, 8.45, 9.02
CREST = 1.83
WINS = ((-4.19, 2.10, 5.10, 7.05), (-1.94, 1.46, 5.10, 7.05), (1.88, 3.72, 5.10, 7.22), (5.14, 0.86, 4.72, 6.42))
PIERS = ((-5.72, 0.56, 8.62), (-2.94, 0.40, 8.62), (-0.70, 0.46, 8.96), (4.36, 0.44, 8.96), (5.82, 0.36, 8.62))
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "tile": "#3f6a58", "tile2": "#d0b26a", "tiles": ("#4c7a66", "#34594b", "#5b8873"), "grout": "#a9b3a4",
        "prism": ("#6f9a96", "#9fc0b4", "#5f8588", "#c4b474"), "scene": {"shade": "#33594c", "wall": "#51412f", "glow": "#a67a44", "cloth": "#8a5a2c"}}
CLOTH = dict(tone="#cfc6bc", joint="#a89c90", tints=("#a3948a", "#ece2d4", "#b9a08e", "#8d827c", "#d9c0aa"), chance=0.7, vary=0.07, long=0.32, high=0.10)


def wall(r):
    """All the brick: like cloth, with bricks on end over the windows, two woven panels and a cut stone in the crest."""
    M.brick(r, **CLOTH)
    r.mottle(1.5, 1.1, 0.08, warm=False)
    r.at(W0, 0.08)
    for x, w, y0, y1 in WINS:
        q = r.box(x - w / 2 - 0.1, y1, x + w / 2 + 0.1, y1 + 0.24)
        r.shade(q * ((r.X - x) % 0.107 < 0.022), "#4a3c36", 0.75)
        r.shade(r.box(x - w / 2, y0 - 0.34, x + w / 2, y0 - 0.14, soft=0.06), "#5a4a42", 0.45)
        M.run_off(r, x - w / 2, x + w / 2, y0 - 0.14, n=4 + int(w * 2), long=(0.2, 0.55), a=(0.3, 0.6))
    for a, b in ((-5.30, -3.25), (-2.62, -1.06)):            # pairs of bricks, across and on end
        q = r.box(a, 7.52, b, 8.12)
        u, v = (r.X - a) / 0.20, (r.Y - 7.52) / 0.20
        turn = (np.floor(u) + np.floor(v)) % 2
        r.fill(mix("#cfc6bc", "#a3948a", 0.35), q)
        r.fill("#ece2d4", q * turn, 0.55)
        r.shade(q * np.where(turn > 0, (v % 0.5) < 0.10, (u % 0.5) < 0.10), "#4a3c36", 0.7)
        r.frame(a - 0.08, 7.44, b + 0.08, 8.20, 0.08, "#8d827c")
    q = r.box(-0.44, 7.60, 4.12, 8.86)                       # the crest: courses that step round the stone
    d = np.abs(r.X - CREST) * 0.55 + np.abs(r.Y - 8.24)
    r.shade(q * ((d % 0.24) < 0.06) * (d < 1.0), "#4a3c36", 0.55)
    r.fill(LIME, r.poly([(CREST - 0.46, 8.24), (CREST, 7.96), (CREST + 0.46, 8.24), (CREST, 8.52)]))
    r.shade(r.poly([(CREST - 0.30, 8.24), (CREST, 8.06), (CREST + 0.30, 8.24), (CREST, 8.42)]), "#8a7c68", 0.6)
    for x, w, top in PIERS:                                  # the piers' raked edges, and rain off their caps
        for s in (-1, 1):
            r.shade(r.box(x + s * w / 2 - 0.03, 4.5, x + s * w / 2 + 0.03, top), "#4a3c36", 0.5)
        M.run_off(r, x - w / 2 + 0.05, x + w / 2 - 0.05, top - 0.3, n=4, long=(0.5, 1.6), a=(0.3, 0.55), colour="#5a4a42")
    r.shade(ramp(r.Y, 7.9, 8.45) * (np.abs(r.X - CREST) > 2.6), "#5a4a42", 0.35)
    r.shade(r.noise(0.8, 1.8, 3) ** 2, "#6d5a50", 0.32)
    r.shade(r.box(W0, 4.5, E0, 4.8) * (1 - ramp(r.Y, 4.5, 4.8)), "#5a4a42", 0.35)
    r.shade(1 - ramp(r.Y, 0.08, 0.6), "#5a4836", 0.5)


def hit(r):
    """The pier by the door, laid again to the height of a man in yellower bricks."""
    M.patch(r, 0.0, 0.0, 0.48, 1.95, tone="#ffeed0", tints=("#f2d9b0", "#fff6e2", "#e6caa0"))
    r.shade(r.box(0, 1.92, 0.48, 2.0), "#3a2e28", 0.6)
    M.crack(r, 0.36, 3.3, 5, way=-1, run=0.05, rise=0.14, pale=0.05)
    r.splash(0.5)


def paint():
    a = M.Atlas(512, seed=1926)
    a.add("brick", (512, 80), (12.8, 2.0), lambda r: M.side_wall(r, **dict(CLOTH, vary=0.05, chance=0.55)), wrap=True)
    a.whole("front", 40, W0, 0.08, E0, TOP, wall)
    a.add("hit", None, (0.48, 3.53), hit, at=(-0.94, 0.08), label="mended pier")
    a.add("shop1", None, (2.50, 3.53), lambda r: M.display(r, LOOK, "steps", bulk=0.60, glass=2.90, head=3.02, bars=(), base="tile", transom="prism"), at=(-5.44, 0.08))
    a.add("shop2", None, (4.74, 3.53), lambda r: M.display(r, LOOK, "shelves", bulk=0.60, glass=2.90, head=3.02, bars=(0.667,), base="tile", transom="prism"), at=(-0.46, 0.08))
    a.add("over", None, (2.00, 1.11), lambda r: over(r), at=(-2.94, 2.50))
    a.add("leaf", None, (0.96, 2.42), lambda r: M.leaf(r, DOOR, glass=(0.20, 0.93)), at=(-2.94, 0.08))
    a.add("leaf2", None, (0.96, 2.42), lambda r: M.leaf(r, DOOR, glass=(0.20, 0.93)), at=(-1.90, 0.08), label="door")
    a.add("stair", None, (1.00, 3.53), lambda r: M.stair_door(r, DOOR, TRIM, "#c39468", "#20120c", high=2.26), at=(4.64, 0.08))
    a.add("up1", None, (2.10, 1.95), lambda r: M.casement(r, TRIM, LIT, DARK, 6, 4, dress=("roller34", "roller58"), posts=(0.5,), vent=(0, 1, 3, 2), seed=0.4), at=(-5.24, 5.10), label="window")
    a.add("up2", None, (1.46, 1.95), lambda r: M.casement(r, TRIM, LIT, DARK, 4, 4, dress=("curtain+plant",), vent=(1, 1, 2, 2), seed=2.0, warm=0.15), at=(-2.67, 5.10), label="window")
    a.add("up3", None, (3.72, 2.12), lambda r: M.casement(r, TRIM, LIT, DARK, 12, 4, dress=("slats", "slats+boxes", "roller22+lamp", "slats"), posts=(0.25, 0.5, 0.75), vent=(3, 1, 3, 2), seed=4.0), at=(0.02, 5.10), label="window")
    a.add("up4", None, (0.86, 1.70), lambda r: M.casement(r, TRIM, LIT, DARK, 2, 4, dress=("",), seed=5.5), at=(4.71, 4.72), label="window on the stairs")
    a.add("band", None, (12.0, 0.69), lambda r: (r.fill(TRIM), r.mottle(0.9, 0.3, 0.08), r.shade(ramp(r.Y, 0.45, 0.69), INK, 0.35)), at=(W0, 3.61), label="beam over the shop")
    a.add("sign", None, (9.76, 0.48), lambda r: M.board(r, "#33594c", "#d0b26a"), at=(-5.46, 3.84))
    a.add("course", None, (12.0, 0.21), lambda r: M.stone(r, LIME, block=1.2, joint="#8a7c68"), at=(W0, 4.30), label="stone course")
    M.indoors(a, 3.92, "#cdbf98", "#4f5a44", first="home")
    a.add("rear", (48, 56), (1.35, 1.60), M.rear_window)
    a.add("roof", (80, 80), (6.0, 6.0), M.roof)
    a.add("floor", (80, 60), (3.0, 2.25), lambda r: M.checks(r, a="#c9bb98", b="#5a6a58"))
    a.add("shelf", (84, 40), (2.6, 1.2), M.shelf_unit)
    a.add("counter", (64, 32), (2.1, 0.96), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("inwin", (76, 82), (3.6, 3.52), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (40, 40), (1.0, 1.0), lambda r: M.stone(r, LIME))
    a.add("trim", (40, 24), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#5f4a30"))
    return a.paint(), a.sheet


def over(r):
    """The light over the doors, 2.00 x 1.11 m: a steel frame, five panes, a lamp showing through the middle one."""
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(5):
        M.pane(r, 0.10 + 0.37 * k, 0.28, 0.42 + 0.37 * k, 0.94, seed=k * 1.3, warm=0.6 if k == 2 else 0.3)
    r.raised(0, 0.0, r.mw, 0.2, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.5, a=0.55)


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 12.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, front, cream, trim = p["brick"], p["front"], p["cream"].uv(), p["trim"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.0)
    VZ, G = S - 1.35, S - 0.09
    left, right = (-5.44, -2.94), (-0.94, 4.28)
    # --- the street
    k.on("wall").posts(front, ((W, -5.44), (-0.94, -0.46), (4.28, 4.64), (5.64, E)), 3.61, W0)
    k.entry(left, (-0.94, -0.94), VZ, G, 3.61, 2.50, p["shop1"], p["shop2"], trim, over=p["over"].uv(), cheek1=p["shop1"].uv(1.15, 0, 2.5, 3.53), cheek2=p["shop2"].uv(0, 0, 1.35, 3.53))
    k.south(-0.46, 4.28, 0.08, 3.61, G, p["shop2"].uv(), vs=(0.17,))
    for x in (-2.80, -1.08):
        k.door_leaf(x, VZ - 0.92, VZ - 0.04, 0.10, 2.46, p["leaf"].uv(), edge=p["wood"].uv())
    k.south(4.64, 5.64, 0.08, 3.61, S - 0.13, p["stair"].uv())
    k.south(W, E, 3.61, 4.30, S + 0.01, p["band"].uv())
    k.down(W, E, S - 0.13, S + 0.01, 3.61, trim, tint=0.7)
    k.box(-5.46, 4.30, 3.84, 4.32, S + 0.01, S + 0.08, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(-5.50, 4.34, 3.61, 3.71, S, S + 0.43, trim, "SUDEW")                     # the canopy, and the rods it hangs on
    k.small = True
    uv = [(trim[0], trim[1]), (trim[2], trim[1]), (trim[2], trim[3]), (trim[0], trim[3])]
    for x in (-2.94, -0.70, 4.30):
        q = [(x, 3.70, S + 0.41), (x, 3.70, S + 0.36), (x, 4.36, S + 0.01), (x, 4.42, S + 0.01)]
        k.shape4(q, uv)
        k.shape4(q[::-1], uv)
    k.small = False
    k.box(W, E, 4.30, 4.51, S, S + 0.13, cream, "SUDEW", uvs={"S": p["course"].uv()})
    # --- upstairs
    k.on("wall").facade(front, W, E, 4.51, PARA, S, WINS, ox=W0, oy=0.08, cut_y=(7.7,))
    a, c = CREST - 2.55, CREST + 2.55
    k.south(a, c, PARA, 8.92, S, front.uv(a - W0, PARA - 0.08, c - W0, 8.84))
    k.north(a, c, PARA, 8.92, S - 0.28, b.uv(0, 0.1, 5.1, 0.57))
    for x, f in ((a, k.west), (c, k.east)):
        f(S - 0.28, S, PARA, 8.92, x, side)
    for i, (x, w, y0, y1) in enumerate(WINS):
        k.window(p["up%d" % (i + 1)].uv(), x, w, y0, y1, S, back=0.13, reveal=side, sill=cream, over=0.09, out=0.13, high=0.14)
    k.thin = True
    for x, w, top in PIERS:
        k.on("wall").box(x - w / 2, x + w / 2, 4.51, top, S, S + 0.11, front.uv(x - w / 2 - W0, 4.43, x + w / 2 - W0, top - 0.08), "SEW", uvs={"E": side, "W": side})
        w = w if abs(x) > 5.5 else w + 0.05
        k.on("painted").box(x - w / 2, x + w / 2, top, top + 0.16, S - 0.02, S + 0.15, cream, "SUDEW")
        k.box(x - w / 4, x + w / 4, top - 0.30, top, S + 0.11, S + 0.15, cream, "SDEW")
    k.thin = False
    for x0, x1, y in ((W, a, PARA), (c, E, PARA), (a - 0.05, c + 0.05, 8.92)):
        k.box(x0, x1, y, y + (0.12 if y == PARA else 0.10), S - 0.30, S + 0.07, cream, "SNUDEW")
    # --- the rest: a skylight and a flue on the roof, the sides, the back, the room
    k.on_roof(0.35, 2.75, ROOF, 8.55, -3.40, -0.20, cream, p["up3"].uv())
    k.on_roof(-5.53, -4.77, ROOF, 9.04, N + 0.72, N + 1.48, side, cream)
    k.behind(ROOF, HIGH, PARA, (1.15, 1.55, 2.38), [(-3.30, 1.45, 1.30, 2.75), (4.10, 1.10, 1.45, 2.75)],
             [(-3.75, 1.35, 5.15, 6.95), (-0.45, 1.35, 5.15, 6.95), (3.35, 1.65, 5.15, 6.95)], 4.30, 1.85, 4.05,
             left, right, VZ, 3.61, 2.50, (-8.20, (0.80, 2.20, 2.50), 0.22), cheek=3.0)
    ct, sh, wood = p["counter"], p["shelf"], p["wood"].uv()
    k.island(-5.15, -4.15, 1.08, -1.50, 5.90, ct.uv(), ct.uv(0, 0, 1.0, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    k.island(0.90, 3.30, 0.96, 5.60, 6.80, sh.uv(), sh.uv(0, 0, 1.2, 1.2), wood)
    k.island(4.52, 5.17, 1.92, -4.30, 1.90, sh.uv(), sh.uv(0, 0, 0.7, 1.2), wood)
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30,), paint, shape, WALL, ("front", "brick"), HIGH, 8.57,
                "Main Street kit, painted: the tapestry-brick front of 1926. `wall` takes the game's tint; outside 2 surfaces, "
                "its room 1 in a part of its own (`inside`), one image painted by its script.",
                far={"roof": ROOF, "jut": 0.12, "lip": 0.1, "crest": [(CREST - 2.55, CREST + 2.55, 8.57, 9.02, -0.3, 0.05)]})
    M.pictures(BASE + "_painted", 30, 9.0, 12.0, ("front", "back", "in", -1.94))
