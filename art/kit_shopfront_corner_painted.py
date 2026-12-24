"""Main Street's shop front kit, painted: `kit_shopfront_corner`, the big corner block (15 m wide, four storeys, cornice
16.33 m), and `kit_shopfront_corner_k`, whose side street is on its left.

1907, dark brown brick with limestone courses, a pale tin cornice and a cut-in corner door behind an iron column. Offices,
then rooms, then more rooms. Each of the two has a painting of its own, so the one is no mirror of the other:
  corner    a kitchen caught fire on the third floor, side street side: soot up the wall over a window that is newer than
            its neighbours, and a scrubbed patch round it.
  corner_k  lighter brick, blue-black iron; the wall bulged and was tied back with a row of iron stars.

Run with:  python3 art/build.py kit_shopfront_corner_painted
Writes kit_shopfront_corner_painted and kit_shopfront_corner_k_painted, each also with see-through shop windows
(..._painted_glass), a _far of each, their records, an image each (1024 wide) and pictures. Brushes and shared shape:
art/lib/oc_painter_main.py.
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

BASE = "kit_shopfront_corner"
LIME = "#d6cdb6"
FRONT0, ROOF, HIGH, PARA = 4.50, 15.13, 15.55, 16.33
XS = (-5.60, -2.80, 0.0, 2.80, 5.60)
ZS = (12.60, 9.45, 6.30, 3.15, 0.00, -3.15, -6.30, -9.45, -12.60)
FLOORS = ((5.15, 7.15), (8.65, 10.65), (12.15, 14.15))
FIRE = (1, 5)                                                # the third floor, the sixth window down the side street
BRICKS = dict(high=0.13, long=0.40)


class Look:
    def __init__(self, k):
        self.k = k
        self.wall = "#a5684a" if k else "#805848"
        self.trim, self.lit, self.dark = ("#2b3f4c", "#8aa2ae", "#101a21") if k else ("#3a4240", "#a0aba2", "#151a19")
        self.gold = "#c79a4a"
        self.door, self.dl, self.dd = ("#7c3b2c", "#d09372", "#2f120c") if k else ("#8a5a2e", "#d9a869", "#36200e")
        self.tin = "#8d9a86" if k else "#cdc2a4"
        self.shop = {"trim": self.trim, "lit": self.lit, "dark": self.dark, "slab": "#3d4a4a" if k else "#59483f", "chip": "#a9b3a8" if k else "#c0a88c",
                     "scene": {"shade": "#8a3b30" if k else "#3d5c4c", "cloth": "#4f6a72" if k else "#7a3a34", "wall": "#4c3f33", "glow": "#987045"}}


def wall(r, mids, wide, side, look):
    """The brick from 4.50 to 15.60 on one street: bands, spandrel panels, weather, and what happened to it."""
    M.brick(r, chance=0.42, **BRICKS)
    r.mottle(2.2, 1.6, 0.09, warm=False)
    r.at(0, FRONT0)
    for y in (4.72, 8.10, 11.62, 14.62, 15.28):              # courses of dark headers
        r.shade(r.box(0, y, wide, y + 0.13) * (0.7 + 0.3 * np.sign(np.sin(r.X * 31))), "#6f625a", 0.5)
    for i, x in enumerate(mids):
        for f, (y0, y1) in enumerate(FLOORS):
            q = r.box(x - 0.85, y1 + 0.26, x + 0.85, y1 + 0.54)                  # bricks on end over the stone
            r.fill("#e6dfd4", q, 0.35)
            r.shade(q * ((r.X - x + 0.85) % 0.13 < 0.03), "#5f5048", 0.6)
            M.run_off(r, x - 0.75, x + 0.75, y0 - 0.14, n=6, long=(0.5, 1.3), a=(0.25, 0.55))
            r.shade(r.box(x - 0.80, y0 - 0.45, x + 0.80, y0 - 0.14, soft=0.08), "#6d5a50", 0.38)
            if f < 2:                                        # a sunk panel in each spandrel
                a, b = y1 + 0.66, FLOORS[f + 1][0] - 0.36
                if b - a > 0.3:
                    r.shade(r.box(x - 0.72, a, x + 0.72, b), "#6d5a50", 0.28)
                    r.shade(r.box(x - 0.72, b - 0.06, x + 0.72, b), "#4a3a34", 0.55)
                    r.light(r.box(x - 0.72, a, x + 0.72, a + 0.04), "#ffffff", 0.3)
    for x in [(a + b) / 2 for a, b in zip(mids, mids[1:])]:  # shallow brick piers between the windows
        for s in (-1, 1):
            r.shade(r.box(x + s * 0.34 - 0.03, 4.75, x + s * 0.34 + 0.03, 14.6), "#5a4a42", 0.5)
        r.light(r.box(x - 0.31, 4.75, x + 0.31, 14.6), "#ffffff", 0.07)
    r.shade(ramp(r.Y, 14.4, 15.6), "#6d5a50", 0.55)
    r.shade(r.noise(1.1, 2.6, 3) ** 2, "#8a7468", 0.32)
    r.shade(1 - ramp(r.Y, 4.55, 5.0), "#6d5a50", 0.30)
    r.shade(r.box(wide - 0.5 if side else 0, 4.5, wide if side else 0.4, 15.6, soft=0.5), "#6d5a50", 0.25)
    if side and not look.k:                                  # the fire
        x, (y0, y1) = mids[FIRE[1]], FLOORS[FIRE[0]]
        q = r.oval(x, y1 - 0.2, 2.3, 2.6, 0.35) * (r.Y > y0 - 0.3)
        r.fill("#fffaf0", q, 0.55)                           # scrubbed
        up = np.clip((r.Y - y1) / 4.2, 0, 1)
        q = (r.Y > y1 - 0.1) * np.clip(1.35 - np.abs(r.X - x + 0.25 * np.sin(r.Y * 2.1)) / (0.85 + 0.60 * up), 0, 1) * (1 - up) ** 0.45
        r.shade(np.clip(q * (0.65 + 0.7 * r.noise(0.5, 0.9, 3)), 0, 1), "#1a1413", 0.95)
        r.shade(r.box(x - 1.0, y0 + 0.7, x + 1.0, y1, soft=0.3), "#2a201d", 0.45)
    if look.k:                                               # iron stars on the rods that hold the wall back
        ys = 10.95
        for x in [(a + b) / 2 for a, b in zip(mids, mids[1:])]:
            for t in range(5):
                a = np.pi / 2 + t * 2 * np.pi / 5
                r.fill("#2a2220", r.poly([(x + 0.38 * np.cos(a), ys + 0.38 * np.sin(a)), (x + 0.16 * np.cos(a + 0.63), ys + 0.16 * np.sin(a + 0.63)),
                                          (x, ys), (x + 0.16 * np.cos(a - 0.63), ys + 0.16 * np.sin(a - 0.63))]))
            r.fill("#7a6a60", r.oval(x, ys, 0.045, 0.045))
            r.drip(x, ys - 0.2, r.rng.uniform(0.8, 1.9), 0.16, "#7a4a30", 0.55)
        if side:
            M.crack(r, 10.0, 10.7, 14, way=1)


def cornice(r, look):
    """Pressed tin, 7.5 m: swagged panels below, the mould above."""
    c = look.tin
    lit, dark = mix(c, "#ffffff", 0.55), mix(c, "#2a2018", 0.75)
    r.fill(c)
    r.mottle(0.8, 0.3, 0.08)
    for k in range(4):
        a = 0.20 + 1.875 * k
        r.raised(a, 0.05, a + 1.48, 0.32, 0.03, sunk=True, lit=lit, dark=dark, a=0.6)
        for u in np.linspace(0, 1, 17):
            r.fill(mix(c, dark, 0.35), r.oval(a + 0.14 + 1.20 * u, 0.25 - 0.46 * (u - u * u), 0.042, 0.032))
            r.light(r.oval(a + 0.13 + 1.20 * u, 0.26 - 0.46 * (u - u * u), 0.025, 0.018), "#ffffff", 0.4)
    r.shade(r.box(0, 0.33, 7.5, 0.40), dark, 0.85)
    for k in range(38):
        r.shade(r.box(0.20 * k, 0.42, 0.20 * k + 0.08, 0.50), dark, 0.6)
    r.fill(lit, r.box(0, 0.52, 7.5, 0.55), 0.7)
    r.shade(r.box(0, 0.60, 7.5, 0.64), dark, 0.5)
    r.fill(lit, r.box(0, 0.74, 7.5, 0.82), 0.6)
    r.fill("#8a4a2a", r.noise(0.25, 0.08, 2) > 0.79, 0.65)
    for _ in range(18):
        r.drip(r.rng.uniform(0.1, 7.4), 0.74, r.rng.uniform(0.2, 0.6), r.rng.uniform(0.04, 0.10), "#5a4430", r.rng.uniform(0.25, 0.6))


def newer(r):
    """The window that was put in after the fire: white aluminium, one big pane over another, a paper blind."""
    M.sash(r, "#d9d8d0", "#ffffff", "#6d6c66", lites=(1, 1), dress=("roller22",), seed=5.0, side=0.17, deep=False)


def painter(k):
    look = Look(k)

    def paint():
        t, l, d = look.trim, look.lit, look.dark
        a = M.Atlas(1024, seed=1908 if k else 1907)
        a.add("brick", (1024, 96), (25.6, 2.6), lambda r: M.side_wall(r, **BRICKS), wrap=True)
        a.add("front", (435, 322), (15.0, 11.1), lambda r: wall(r, [x + 7.5 for x in XS], 15.0, False, look))
        a.add("side", (870, 322), (30.0, 11.1), lambda r: wall(r, [15.0 - z for z in ZS], 30.0, True, look))
        kinds = ("slats", "cafe", "drape", "steps") if k else ("shelves", "drape", "slats", "modern")
        for i, what in enumerate(kinds):
            a.add("shop%d" % (i + 1), (156, 146), (3.90, 3.61), lambda r, what=what: M.display(r, look.shop, what, base="chips", bulk=0.70, glass=2.92, head=3.04, transom="plain" if k else "prism"))
        a.add("stair", (44, 146), (1.02, 3.61), lambda r: M.stair_door(r, look.door, t, look.dl, look.dd, high=2.44))
        a.add("leaf", (44, 104), (0.96, 2.38), lambda r: M.leaf(r, look.door, lit=look.dl, dark=look.dd))
        dress = (("roller40",), ("slats",), ("curtain+plant",), ("roller22+boxes",), ("drapes+lamp",), ("roller62+cooler",)) if not k else \
                (("slats",), ("roller30+cat",), ("drapes",), ("roller55",), ("curtain+lamp",), ("slats+boxes",))
        for i, w in enumerate(dress):
            a.add("up%d" % (i + 1), (50, 68), (1.45, 2.0), lambda r, w=w, i=i: M.sash(r, t, l, d, lites=(2, 1), dress=w, seed=0.9 * i + (4 if k else 0), warm=0.25 if "lamp" in w[0] else 0.0))
        a.add("new", (50, 68), (1.45, 2.0), newer)
        a.add("cornice", (240, 28), (7.5, 0.82), lambda r: cornice(r, look))
        a.add("sign", (220, 16), (7.25, 0.42), lambda r: M.board(r, mix(t, d, 0.35), look.gold))
        M.indoors(a, 4.02, "#c2b48f" if k else "#b7bda6", "#5a3f2b", first="home" if k else "gifts")
        a.add("rear", (52, 72), (1.25, 1.84), lambda r: M.rear_window(r))
        a.add("roof", (84, 84), (6.0, 6.0), M.roof)
        a.add("floor", (84, 64), (3.0, 2.25), lambda r: M.boards(r, "#80592f"))
        a.add("shelf", (92, 58), (2.6, 1.6), M.shelf_unit)
        a.add("counter", (72, 34), (2.1, 0.96), M.counter)
        a.add("step", (56, 36), (2.0, 1.25), M.step)
        a.add("mosaic", (96, 96), (2.8, 2.8), M.mosaic)
        a.add("inwin", (90, 92), (3.6, 3.6), lambda r: M.street_glass(r, t))
        a.add("cream", (48, 48), (1.0, 1.0), lambda r: M.stone(r, LIME))
        a.add("course", (225, 12), (7.5, 0.26), lambda r: M.stone(r, LIME, block=1.25))
        a.add("lintel", (56, 12), (1.69, 0.26), lambda r: M.lintel(r, LIME))
        a.add("column", (22, 146), (0.38, 3.6), lambda r: M.column(r, t, l, d, look.gold))
        a.add("trim", (40, 24), (1.0, 0.6), M.swatch(t, edge=0.04))
        a.add("tinny", (40, 24), (1.0, 0.6), M.swatch(look.tin, edge=0.04))
        a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#6d4a2c"))
        return a.paint(), a.sheet
    return paint


def shape(sheet, p, name, deep, turn):
    kk = "_k" in name
    k = M.Front(sheet, p, name, deep, 15.0)
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, trim, tin, wood, b = p["cream"].uv(), p["trim"].uv(), p["tinny"].uv(), p["wood"].uv(), p["brick"]
    side = b.uv(0.0, 0.0, 0.3, 2.3)
    H, G, VX, VZ, DOOR = 3.69, 0.10, 4.70, S - 2.80, 2.52
    # --- the main street's windows and piers
    shop = [p["shop%d" % (i + 1)].uv() for i in range(4)]
    k.piers(((W, -7.0), (-3.38, -2.92), (0.62, 1.08), (4.30, VX)), H)
    for i, (a, c) in enumerate(((-7.0, -3.38), (-2.92, 0.62), (1.08, 4.30))):
        k.south(a, c, 0.08, H, S - G, shop[(i + kk) % 4], vs=(0.2,))
    # --- the side street's
    k.on("wall")
    for z0, z1 in ((11.78, 12.20), (7.24, 7.76), (2.74, 3.26), (-1.78, -1.22), (-4.68, -4.12)):
        y, lo = 0.08, 0.0
        while y < H - 1e-6:
            hi = min(b.mh, lo + H - y, 1.4 if y < 0.1 else 9)
            k.east(z0, z1, y, y + hi - lo, E, b.uv(20 - z1, lo, 20 - z0, hi))
            y, lo = y + hi - lo, hi % b.mh
        k.south(E - G, E, 0.08, H, z1, side, tint=0.7)
        k.north(E - G, E, 0.08, H, z0, side, tint=0.7)
    k.on("painted")
    for i, (a, c) in enumerate(((7.76, 11.78), (3.26, 7.24), (-1.22, 2.74))):
        k.east(a, c, 0.08, H, E - G, shop[(i + 1 + 2 * kk) % 4] if i != 1 else flip(shop[(i + 1 + 2 * kk) % 4]), vs=(0.2,))
    q = p["shop1" if kk else "shop4"]
    k.east(-4.12, -1.78, 0.08, H, E - G, q.uv(0, 0, 2.34, q.mh) if not kk else q.uv(1.56, 0, 3.90, q.mh), vs=(0.2,))
    st = p["stair"].uv()                                     # the way up: two leaves
    k.east(-5.70, -4.68, 0.08, H, E - 0.12, st)
    k.east(-6.72, -5.70, 0.08, H, E - 0.12, flip(st))
    k.box(E, E + 0.30, 0.0, 0.08, -6.80, -4.60, p["step"].uv(), "EUSN")
    k.on("wall")                                             # the plain end of it, with the back office's windows
    low = [(z, 1.50, 1.20, 3.10) for z in (-9.20, -12.40)]
    for y0, y1, lo in ((0.08, 1.20, 0.0), (1.20, 3.10, 0.5), (3.10, H, 0.0)):
        k.side_facade(b, N, -6.72, y0, y1, E, low if y0 == 1.20 else (), oz=S, oy=y0 - lo)
    for z, w, y0, y1 in low:
        k.bay("E", p["rear"].uv(), z, w, y0, y1, E, reveal=side, head=p["lintel"].uv())
        k.on("painted").box(E, E + 0.10, y0 - 0.13, y0, z - 0.85, z + 0.85, cream, "EUSN")
        k.on("wall")
    k.on("painted")
    # --- the cut-in corner: glass on one hand, two doors standing open, the iron column
    uv = shop[3 if not kk else 0]
    k.east(VZ, S - 0.10, 0.08, H, VX, uv, vs=(0.2,))
    k.south(VX, 5.05, 0.08, H, VZ, trim)
    k.south(7.15, E, 0.08, H, VZ, trim)
    ov = p["shop2"]
    k.south(5.05, 7.15, DOOR, H, VZ, ov.uv(0.0, 2.66, 2.1, ov.mh))
    for x in (5.10, 7.10):
        k.door_leaf(x, VZ - 1.0, VZ - 0.04, 0.10, 2.46, p["leaf"].uv(), edge=wood)
    k.south(E - 0.10, E, 0.08, H, VZ + 0.0, side)
    k.up(VX, E, VZ, S, FL + 0.004, p["mosaic"].uv())
    k.down(VX, E, VZ, S, H, p["tin"].uv())
    co = p["column"]
    k.thin = True
    cx, cz = E - 0.30, S - 0.30
    k.box(cx - 0.28, cx + 0.28, 0.08, 0.70, cz - 0.28, cz + 0.28, cream, "NSEWU")
    k.box(cx - 0.19, cx + 0.19, 0.70, H, cz - 0.19, cz + 0.19, co.uv(0, 0.62, 0.38, 3.6), "NSEW")
    k.box(cx - 0.27, cx + 0.27, 3.44, H - 0.02, cz - 0.27, cz + 0.27, co.uv(0, 3.10, 0.38, 3.36), "NSEWD")
    k.thin = False
    # --- the beam, the blank boards, the stone course
    k.wrap(H, 3.95, 0.07, p["trim"], n=(1, 2), top=False)
    k.wrap(3.95, 4.34, 0.05, p["sign"], n=(2, 4), top=False, under=False)
    course = p["course"]
    k.wrap(4.33, 4.59, 0.13, course, n=(2, 4))
    k.wrap(11.34, 11.54, 0.10, course, n=(2, 4))
    k.small = True
    for y0, _ in FLOORS:                                     # sills in one long course each
        k.wrap(y0 - 0.13, y0, 0.10, course, n=(2, 4))
    k.small = False
    # --- three floors of windows
    k.on("wall").facade(p["front"], W, E, 4.50, 15.55, S, [(x, 1.45, y0, y1) for y0, y1 in FLOORS for x in XS], oy=FRONT0, cut_y=(11.44,))
    k.side_facade(p["side"], N, S, 4.50, 15.55, E, [(z, 1.45, y0, y1) for y0, y1 in FLOORS for z in ZS], oz=S, oy=FRONT0, cut_y=(11.44,))
    ups = [p["up%d" % (i + 1)].uv() for i in range(6)]
    for f, (y0, y1) in enumerate(FLOORS):
        for way, mids, at in (("S", XS, S), ("E", ZS, E)):
            for i, c in enumerate(mids):
                n = (i * 5 + f * 7 + (3 if way == "E" else 0) + i * i) % 11
                uv = ups[n % 6]
                uv = flip(uv) if n % 2 else uv
                if way == "E" and (f, i) == FIRE and not kk:
                    uv = p["new"].uv()
                k.bay(way, uv, c, 1.45, y0, y1, at, reveal=side)
                k.on("painted")                              # the stone over it: one face, not the brick's colour
                if way == "S":
                    k.south(c - 0.845, c + 0.845, y1, y1 + 0.26, at + 0.03, p["lintel"].uv())
                else:
                    k.east(c - 0.845, c + 0.845, y1, y1 + 0.26, at + 0.03, p["lintel"].uv())
    # --- the cornice, its brackets, the stepped crest over the corner
    c = p["cornice"]
    k.on("painted")
    k.wrap(15.51, 15.89, 0.14, c, 0.0, 0.38, n=(2, 4), top=False)
    k.wrap(15.87, PARA, 0.62, c, 0.40, 0.82, n=(2, 4), top=False)
    k.up(W, E + 0.62, S - 0.28, S + 0.62, PARA, p["roof"].uv(0, 0, 6, 0.9))
    k.up(E - 0.28, E + 0.62, N, S - 0.28, PARA, p["roof"].uv(0, 0, 0.9, 6))
    k.thin = True
    for i in range(5):
        x = W + 0.12 + 3.69 * i
        k.south(x - 0.09, x + 0.09, 15.53, 15.88, S + 0.46, tin)
        k.east(S + 0.14, S + 0.46, 15.53, 15.88, x + 0.09, tin, tint=0.85)
    for i in range(9):
        z = S - 0.25 - 3.68 * i
        k.east(z - 0.09, z + 0.09, 15.53, 15.88, E + 0.46, tin)
        k.south(E + 0.14, E + 0.46, 15.53, 15.88, z + 0.09, tin, tint=0.85)
    k.thin = False
    k.on("wall")
    k.box(3.70, E + 0.05, PARA, 17.14, S - 0.37, S + 0.05, b.uv(1, 0.2, 4.85, 1.04), "SNWE", uvs={"W": side, "E": b.uv(5, 0.2, 5.42, 1.04)})
    k.box(E - 0.37, E + 0.05, PARA, 17.14, S - 3.80, S - 0.37, b.uv(6, 0.2, 9.4, 1.04), "EWN", uvs={"N": side})
    k.on("painted")
    k.box(3.62, E + 0.14, 17.10, 17.26, S - 0.42, S + 0.14, p["course"].uv(0, 0, 4, 0.26), "SNEWUD")
    k.box(E - 0.42, E + 0.14, 17.10, 17.26, S - 3.88, S - 0.42, p["course"].uv(0, 0, 4, 0.26), "NEWUD", uvs={"N": cream, "U": cream, "D": cream})
    # --- the blank side, the roof, the alley
    k.party(HIGH, PARA, cheek=3.6, sides="W")
    k.top(ROOF, HIGH, PARA, cells=(2, 3), east=PARA)
    k.on("wall").north(E - 0.28, E, HIGH, PARA, N, side)
    k.alley(HIGH, (-2.40, 1.60, 2.38), low=[(2.40, 1.50, 1.25, 2.75, "rear")], floor2=4.4,
            up=[(x, 1.25, y, y + 1.80, "rear") for y in (5.15, 8.65, 12.15) for x in (-4.20, 0.0, 4.20)])
    k.on("painted").door_leaf(-1.68, N + 0.36, N + 1.68, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-3.45, -1.35, 1.0))
    u = p["step"]
    k.east(N, S, -0.45, 0.08, E, u.uv(0, 0, u.mw, 0.3))
    k.up(E - 0.20, E, N, S - 0.2, 0.08, u.uv(0, 0, 0.2, u.mh))
    k.up(-3.20, -1.60, N, N + 0.34, FL, u.uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.35, E - 0.35, 4.11, N + 0.34, S - 0.34
    k.room(x0, x1, top, z0, z1, tile=(3, 6), ceil=(3, 6), sides="W")
    k.room_end(x0, x1, FL, top, z0, [(-2.40, 1.60, FL, 2.38), (2.40, 1.50, 1.25, 2.75)])
    k.south(1.65, 3.15, 1.25, 2.75, z0 - 0.02, p["rear"].uv())
    iw = p["inwin"]
    for i, (a, c) in enumerate(((x0, -3.15), (-3.15, 0.85), (0.85, VX - 0.10))):
        k.north(a, c, FL, H, z1, flip(iw.uv()) if i % 2 else iw.uv())
    k.room_end(x0, VX - 0.10, H, top, z1, way="north")
    k.west(VZ - 0.12, z1, FL, H, VX - 0.10, iw.uv(0, 0, 2.6, iw.mh))
    k.room_end(VZ - 0.12, z1, H, top, VX - 0.10, way="west")
    k.room_end(VX - 0.10, x1, FL, top, VZ - 0.12, [(6.10, 2.10, FL, DOOR)], way="north")
    k.down(5.05, 7.15, VZ - 0.12, VZ, DOOR, wood)
    for x, f in ((5.05, k.east), (7.15, k.west)):
        f(VZ - 0.12, VZ, FL, DOOR, x, wood)
    for i, (a, c) in enumerate(((7.50, VZ - 0.12), (3.00, 7.50), (-1.50, 3.00), (-4.12, -1.50))):
        k.west(a, c, FL, H, x1, flip(iw.uv()) if i % 2 else iw.uv())
    k.room_end(-4.12, VZ - 0.12, H, top, x1, way="west")
    if k.glass:                                              # the piers between the windows, from indoors
        for a, c in ((x0, -7.0), (-3.38, -2.92), (0.62, 1.08), (4.30, VX - 0.10)):
            k.room_end(a, c, FL, H, z1, way="north")
        for a, c in ((11.78, VZ - 0.12), (7.24, 7.76), (2.74, 3.26), (-1.78, -1.22), (-4.12, -4.0)):
            k.room_end(a, c, FL, H, x1, way="west")
    rm = p["room"]
    k.west(-8.0, -4.12, FL, top, x1, rm.uv(0, 0, 3.88, rm.mh), vs=(0.25,))
    k.west(z0, -8.0, FL, top, x1, flip(rm.uv()), vs=(0.25,))
    sh, ct = p["shelf"], p["counter"]
    k.island(-6.075, -5.125, 1.04, 0.40, 8.60, ct.uv(), ct.uv(0, 0, 0.9, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    for x in (-1.00, 3.20):
        for z in (4.50, -1.80):
            k.island(x - 0.425, x + 0.425, 1.72, z - 2.40, z + 2.40, sh.uv(), sh.uv(0, 0, 0.8, 1.6), wood)
    k.show = 3
    k.thin = True
    for x in (-2.50, 2.50):
        for z in (-1.50, 5.50):
            k.box(x - 0.12, x + 0.12, 0.08, top, z - 0.12, z + 0.12, co.uv(), "NSEW")
    k.thin = False
    k.partition(x0, x1, top, -8.0, (-2.20, 2.40, 2.52), thick=0.22)
    return k


if __name__ == "__main__":
    for kk in (False, True):
        look = Look(kk)
        n = M.build_set(BASE, (30,), painter(kk), shape, look.wall, ("front", "side", "brick"), HIGH, PARA,
                        "Main Street kit, painted: the four-storey corner of 1907%s. `wall` takes the game's tint; outside 2 surfaces, its room 1 in a "
                        "part of its own (`inside`), one 1024-wide image painted by its script." % (", its side street on its left, with a painting of its own" if kk else ""),
                        tail="_k" if kk else "", mirror=kk,
                        far={"roof": ROOF, "jut": 0.62, "lip": 0.2, "faces": 2, "size": (512, 256), "crest": [(3.7, 7.55, PARA, 17.26, -0.37, 0.1), (7.13, 7.55, PARA, 17.26, -3.8, -0.37)]})
        M.pictures(n, 30, 17.2, 15.0, ("front", "back", "in", -6.1 if kk else 6.1), side=-1 if kk else 1)
