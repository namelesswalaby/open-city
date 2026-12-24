"""Main Street's shop front kit, painted: `kit_shopfront_wide_b_25`, the white-tiled front of 1911 on a lot 25 m deep (12.00 m
wide, three storeys, top 14.05 m), for any trade: no words in its windows. The 30 m one is the hardware store
(kit_shopfront_wide_b_painted.py), whose tiles, piers and cornice these are.

This one has oxblood window frames and shop fronts. Its flaw: a panel between the floors lost its glaze to the frost and was
made good in plain cement. The 20 m one is painted by kit_shopfront_wide_b_20_painted.py, which gives this script other
colours, other windows and another flaw.

Run with:  python3 art/build.py kit_shopfront_wide_b_25_painted
Writes kit_shopfront_wide_b_25_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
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
import kit_shopfront_wide_b_painted as T                     # the tiles: its brushes, in the colours given here
import oc_painter_main as M
from oc_painter_main import INK, flip, mix, ramp

BASE = "kit_shopfront_wide_b"
W0, E0, ROOF, HIGH, PARA, TOP = -6.0, 6.0, 12.04, 12.40, 13.53, 14.05
CX = (-3.65, 0.0, 3.65)
PIERS = ((-6.0, -5.30), (-2.14, -1.50), (1.50, 2.14), (5.30, 6.0))
FEET = ((-6.0, -5.42), (4.00, 4.49), (5.61, 6.0))
TWENTY_FIVE = dict(
    deep=25, trim="#6e2f2a", lit="#c98d7c", dark="#2c100f", door="#33463f", tiles=("#f0e4c8", "#fdf4da", "#b7a27c"), wall="#a9745c",
    look={"tile": "#7d3a33", "tile2": "#e8d6a8", "tiles": ("#8a453c", "#6d302b"), "grout": "#cdbfa8", "prism": ("#a9b88a", "#d8c07a", "#8fa79a", "#c9a06a"),
          "scene": {"shade": "#5a3a4a", "wall": "#4c3b2c", "glow": "#a07640", "cloth": "#4d6a5a"}},
    scenes=("cafe", "steps"), bays=((0, 1), (1, 0), (0, 0), (1, 1), (0, 1), (1, 0)), first="food", room=("#d9c79c", "#6a3f34"),
    flaw="cement", sign=("#4c201d", "#d9b86a"))


def cement(f, p):
    """The panel under the third floor's east window, made good."""
    r = f.cut(2.36 + 6, 7.60 - 0.08, 4.94 + 6, 8.50 - 0.08, "mended panel")
    r.fill("#c4beb0")
    r.mottle(0.5, 0.3, 0.10)
    r.shade(r.noise(0.9, 0.10, 2) ** 2, "#8a8272", 0.35)     # the trowel
    r.raised(0.0, 0.0, r.mw, r.mh, 0.035, a=0.5)
    M.crack(r, 0.7, 0.84, 6, way=1, run=0.10, rise=0.12, pale=0.0)
    for x in (0.3, 1.2, 2.2):
        r.drip(x, 0.6, 0.5, 0.09, "#7a6248", 0.5)


def missing(f, p):
    """Tiles off the foot of a pier, over the shop: the brick behind them."""
    r = f.cut(1.50 + 6, 4.61 - 0.08, 2.14 + 6, 7.0 - 0.08, "pier with tiles gone")
    e = 1.45 + 0.35 * np.floor(r.X / 0.22) % 0.8 + 0.20 * (np.floor(r.Y / 0.31) % 2)
    q = r.box(0.0, 0.34, 0.64, 2.2) * (r.Y < e + 0.2)
    row = np.floor(r.Y / 0.10)
    r.fill("#8f5a44", q)
    r.fill("#a86d50", q * (((r.X + 0.11 * (row % 2)) / 0.22 + 3 * row) % 3 < 1), 0.8)
    r.shade(q * (((r.Y / 0.10) % 1 < 0.16) | (((r.X + 0.11 * (row % 2)) / 0.22) % 1 < 0.08)), "#d8c8b0", 0.55)
    r.shade(q * (r.Y > e + 0.08), INK, 0.55)
    r.shade(r.box(0, 0.26, 0.64, 0.34), INK, 0.4)


FLAWS = {"cement": cement, "missing": missing}


def over(r, o):
    r.fill(o["trim"])
    r.mottle(0.6, 0.3, 0.08)
    for k in range(3):
        M.pane(r, 0.10 + 0.65 * k, 0.24, 0.70 + 0.65 * k, 1.02, seed=k * 2.1, warm=0.35)
    r.raised(0, 0.0, r.mw, 0.17, 0.03, lit=o["lit"], dark=o["dark"])
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.4, a=0.5)


def paint(o):
    T.GREEN, T.GREEN_LIT, T.GREEN_DARK = o["trim"], o["lit"], o["dark"]
    T.STONE, T.STONE_LIT, T.STONE_JOINT = o["tiles"]
    trim, lit, dark = o["trim"], o["lit"], o["dark"]
    look = dict(o["look"], trim=trim, lit=lit, dark=dark)
    a = M.Atlas(512, seed=1911 + o["deep"])
    a.add("brick", (512, 92), (12.8, 2.3), lambda r: M.side_wall(r), wrap=True)
    a.whole("front", 36, W0, 0.08, E0, TOP, T.stone)
    for i, (top, turned) in enumerate(o["bays"]):
        y0, y1 = ((4.40, 8.10), (8.10, 11.95))[i // 3]

        def bay(r, top=top, turned=turned):
            r.mw, r.mh = 3.65, 3.70
            r._measure()
            lamps = len(r.sheet.lamps)
            T.bay(r, bool(top))
            if turned:
                T.mirror(r)
                r.sheet.lamps[lamps:] = [(q, r.mw - x1, c, r.mw - x0, d) for q, x0, c, x1, d in r.sheet.lamps[lamps:]]
        a.add("bay%d" % i, None, (3.65, y1 - y0), bay, at=(CX[i % 3] - 1.825, y0), label="window")
    for i, (x0, x1) in enumerate(PIERS):
        def pier(r):
            r.mw, r.mh = 0.64, 7.70
            r._measure()
            T.pier(r)
        a.add("pier%d" % i, None, (x1 - x0, 7.34), pier, at=(x0, 4.61), label="pier")
    for i, (x0, x1) in enumerate(FEET):
        def foot(r):
            r.mw, r.mh = 0.64, 3.54
            r._measure()
            T.pier(r)
        a.add("foot%d" % i, None, (x1 - x0, 3.54), foot, at=(x0, 0.08), label="pier")
    shop = dict(bulk=0.66, glass=2.90, head=3.02, base="tile")
    a.add("shop1", None, (3.62, 3.54), lambda r: M.display(r, look, o["scenes"][0], **shop), at=(-5.42, 0.08))
    a.add("shop2", None, (3.70, 3.54), lambda r: M.display(r, look, o["scenes"][1], bars=(0.36,), **shop), at=(0.30, 0.08))
    a.add("over", None, (2.10, 1.14), lambda r: over(r, o), at=(-1.80, 2.48))
    a.add("leaf", None, (0.92, 2.36), lambda r: M.leaf(r, o["door"]), at=(-1.71, 0.10))
    a.add("stair", None, (1.12, 3.54), lambda r: M.stair_door(r, o["door"], trim, "#b0a48a", "#141210", high=2.36), at=(4.49, 0.08))
    a.add("lintel", None, (12.0, 0.24), lambda r: (r.fill(trim), r.mottle(0.6, 0.2, 0.10), r.light(r.box(0, 0.18, 12, 0.24), alpha=0.25)), at=(W0, 3.62), label="beam over the shop")
    a.add("sign", None, (11.56, 0.46), lambda r: M.board(r, *o["sign"]), at=(-5.78, 3.87))
    a.add("belt", None, (12.0, 0.26), lambda r: (setattr(r, "mh", 0.38), r._measure(), T.cornice(r, 0.24)), at=(W0, 4.35), label="moulding over the sign")
    a.add("cornice", None, (12.0, 0.58), lambda r: (setattr(r, "mh", 0.62), r._measure(), T.cornice(r)), at=(W0, 11.95))

    def crest(r):
        T.stone(r)
        r.light(r.box(0, 0.86, 12, 1.0), alpha=0.5)
        r.shade(r.box(0, 0.80, 12, 0.86), T.STAIN, 0.6)
        r.shade(1 - ramp(r.Y, 0, 0.25), T.SOOT, 0.45)
        for _ in range(18):
            r.drip(r.rng.uniform(0.2, 11.8), 0.82, r.rng.uniform(0.3, 0.75), r.rng.uniform(0.05, 0.11), T.STAIN, r.rng.uniform(0.25, 0.55))
    a.add("crest", None, (12.0, 1.0), crest, at=(W0, 12.53), label="top of the front")

    def brow(r):
        r.fill("#efe2c0")
        r.mottle(0.7, 0.3, 0.06)
        r.raised(0.02, 0.02, 5.78, 0.50, 0.05)
        for k in range(9):                                   # a row of plain discs: no year on this one
            r.shade(r.oval(0.52 + 0.595 * k, 0.24, 0.15, 0.15), T.STAIN, 0.6)
            r.fill("#f6ebcb", r.oval(0.50 + 0.595 * k, 0.26, 0.135, 0.135))
            r.fill(trim, r.oval(0.50 + 0.595 * k, 0.26, 0.07, 0.07), 0.7)
    a.add("brow", None, (5.80, 0.52), brow, at=(-2.90, 13.53), label="raised middle")
    M.indoors(a, 4.056, *o["room"], first=o["first"])
    a.add("rear", (48, 66), (1.30, 1.80), M.rear_window)
    a.add("roof", (76, 76), (6.0, 6.0), M.roof)
    a.add("floor", (76, 57), (3.0, 2.25), (lambda r: M.checks(r, a="#d6cdb8", b=mix(trim, "#5a5450", 0.4))) if o["deep"] == 20 else M.boards)
    a.add("shelf", (84, 58), (2.6, 1.7), M.shelf_unit)
    a.add("counter", (64, 32), (2.1, 1.0), M.counter)
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("tiles", (74, 46), (2.1, 1.30), lambda r: M.mosaic(r, field="#dcd4c0", line=trim, dark="#33403e"), label="tiles in the doorway")
    a.add("inwin", (70, 72), (3.6, 3.52), lambda r: M.street_glass(r, trim))
    a.add("cream", (36, 60), (0.75, 1.25), lambda r: M.stone(r, mix(T.STONE, "#ffffff", 0.1)))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(trim, edge=0.04))
    a.add("lead", (40, 18), (1.6, 0.4), M.swatch("#6e675c", seam=0.4), label="lead on the cornice")
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6d4a2c"))
    p = a.paint()
    if o.get("glaze"):                                       # another glaze: every pale tile takes it, not what hangs behind the glass
        f = p["front"]
        lo, hi = f.px.min(axis=2), f.px.max(axis=2)
        m = ramp(lo, 0.25, 0.5) * (hi - lo < 0.32) * np.clip((f.Y > 4.27) + sum(f.box(x0 - W0, 0, x1 - W0, 3.54) for x0, x1 in FEET), 0, 1)
        for q, x0, y0, x1, y1 in a.sheet.lamps:
            if q.home and q.home[0] is f:
                q_ = q.box(x0, y0, x1, y1)
                h, w = q_.shape
                y, x = q.home[2] * a.sheet.ss, q.home[1] * a.sheet.ss
                m[y:y + h, x:x + w] *= 1 - q_
        f.px[:] *= 1 + m[..., None] * (np.array(o["glaze"], np.float32) - 1)
    FLAWS[o["flaw"]](p["front"], p)
    return p, a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 12.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, cream, trim, wood = p["brick"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    front, side = p["front"], p["front"].uv(0.02, 1.2, 0.20, 3.2)
    VZ, G = S - 1.30, S - 0.08
    left, right = (-5.42, -1.80), (0.30, 4.00)
    # --- the street
    k.on("painted")
    for i, (x0, x1) in enumerate(FEET):
        k.south(x0, x1, 0.08, 3.62, S, p["foot%d" % i].uv())
        for x, f, end in ((x0, k.west, W), (x1, k.east, E)):
            if abs(x - end) > 0.01:
                f(S - 0.12, S, 0.08, 3.62, x, cream, tint=0.75)
    k.entry(left, right, VZ, G, 3.62, 2.48, p["shop1"], p["shop2"], trim, over=p["over"].uv(), step="tiles")
    for x in (-1.71, 0.21):
        k.door_leaf(x, VZ - 0.98, VZ - 0.06, 0.10, 2.46, p["leaf"].uv(), edge=wood)
    k.south(4.49, 5.61, 0.08, 3.62, S - 0.12, p["stair"].uv())
    k.box(W, E, 3.62, 3.86, S - 0.12, S + 0.10, trim, "SDEW", uvs={"S": p["lintel"].uv()})
    k.south(W, E, 3.86, 4.35, S + 0.02, trim)
    k.box(-5.78, 5.78, 3.87, 4.33, S + 0.02, S + 0.08, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.35, 4.61, S, S + 0.19, cream, "SUDEW", uvs={"S": p["belt"].uv()})
    # --- floors 2 and 3
    for i in range(6):
        y0, y1 = ((4.40, 8.10), (8.10, 11.95))[i // 3]
        cx = CX[i % 3]
        k.south(cx - 1.825, cx + 1.825, max(y0, 4.61), y1, S, p["bay%d" % i].uv(0, (max(y0, 4.61) - y0) / (y1 - y0) * 3.70, 3.65, 3.70), vs=(0.5,))
        sy = y0 + 0.70 * (y1 - y0) / 3.70
        k.small = True
        k.box(cx - 1.445, cx + 1.445, sy - 0.16, sy, S, S + 0.13, cream, "SUDEW")
        k.small = False
    k.thin = True
    for i, (x0, x1) in enumerate(PIERS):
        q = p["pier%d" % i]
        k.box(x0, x1, 4.61, 11.95, S, S + 0.13, q.uv(0, 0, 0.12, 7.7), "SEW", uvs={"S": q.uv()}, vs=(0.5,))
    k.thin = False
    # --- cornice and stepped crest
    co = p["cornice"]
    k.box(W, E, 11.95, 12.17, S, S + 0.28, cream, "SDEW", uvs={"S": co.uv(0, 0, 12, 0.24)})
    k.box(W, E, 12.17, 12.53, S, S + 0.52, cream, "SDUEW", uvs={"S": co.uv(0, 0.24, 12, 0.62), "U": p["lead"].uv()})
    k.south(W, E, 12.53, 13.53, S + 0.12, p["crest"].uv())
    k.box(W, E, 12.40, 13.53, S - 0.30, S + 0.12, side, "EW")
    for x0, x1 in ((W, -2.90), (2.90, E)):
        k.up(x0, x1, S - 0.30, S + 0.12, 13.53, cream)
    k.box(-2.90, 2.90, 13.53, 14.05, S - 0.23, S + 0.15, cream, "SNUEW", uvs={"S": p["brow"].uv()})
    # --- the rest
    z = deep / 30.0                                          # (the door and windows at the back are the same on every lot)
    k.behind(ROOF, HIGH, PARA, (-2.20, 1.60, 2.38), [(2.40, 1.50, 1.25, 2.75)], [(x, 1.30, y - 0.90, y + 0.90) for y in (6.15, 9.85) for x in (-3.60, 0.0, 3.60)],
             4.40, -1.48, 4.16, left, right, VZ, 3.62, 2.48, (-8.0 * z, (-1.60, 2.20, 2.50), 0.22), cheek=3.0, tile=(3, 7 if deep == 25 else 5), ceil=(4, 7 if deep == 25 else 6))
    ct, sh = p["counter"], p["shelf"]
    k.island(-4.90, -0.70, 1.08, -3.95, -3.05, ct.uv(), ct.uv(0, 0, 1.0, 1.0), ct.uv(0, 0.90, 2.1, 0.99))
    return k


def make(o):
    name = "%s_%d_painted" % (BASE, o["deep"])
    M.build_set(BASE, (o["deep"],), lambda: paint(o), shape, o["wall"], ("brick",), HIGH, 13.53,
                "Main Street kit, painted: the white-tiled front of 1911, for any trade. `wall` takes the game's tint (its sides and back); outside "
                "2 surfaces, its room 1 in a part of its own (`inside`), one image painted by its script.",
                far={"roof": ROOF, "jut": 0.52, "lip": 1.3, "crest": [(-2.9, 2.9, 13.53, 14.05, -0.23, 0.15)]}, own=name)
    M.pictures(name, o["deep"], 14.0, 12.0, ("front", "back", "in", -0.75))


if __name__ == "__main__":
    make(TWENTY_FIVE)
