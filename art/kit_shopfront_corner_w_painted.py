"""Main Street's shop front kit, painted: `kit_shopfront_corner_w`, the striped corner (15 m wide, three storeys, cornice
14.20 m, crest 15.56 m), its side street on its left.

1896: amber brick banded with red-brown sandstone, round-headed hoods over the top floor, a corner door behind a pier of
rough stone. Its flaw: the iron stairs that hung on its side for ninety years were cut down for scrap; the wall kept their
shape, clean brick where the ironwork was, and rust where its bolts still are.

The shape is made with its side street on the right, as the other corners are, and turned over when it is built.
Run with:  python3 art/build.py kit_shopfront_corner_w_painted
Writes kit_shopfront_corner_w_painted, the same with see-through shop windows (..._painted_glass), their _far, records, the
image (1024), its guide and layout, and pictures. Brushes and shared shape: art/lib/oc_painter_main.py. To repaint it by
hand: art/hand/README.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import FL, INK, flip, mix, ramp

BASE = "kit_shopfront_corner_w"
WALL = "#c68f58"
SAND, SLIT, SDARK = "#a8745c", "#d9ab8f", "#5a3529"          # the sandstone
TRIM, LIT, DARK = "#4b3147", "#a98ba2", "#1e1220"            # plum paint
TIN = "#c3ad88"
DOOR = "#3f6156"
FRONT0, FRONT1, ROOF, HIGH, PARA = 4.66, 13.50, 13.43, 13.75, 14.20    # ROOF: the slab's top, where its solid is (the old model's ROOF_Y is its middle)
XS = ((5.80, 2.20), (2.45, 1.32), (0.85, 1.32), (-1.75, 1.32), (-3.35, 1.32), (-5.75, 1.42))
ZS = ((12.60, 2.20), (9.10, 1.36), (6.90, 1.36), (3.10, 1.36), (0.90, 1.36), (-2.60, 1.42), (-8.30, 1.42), (-11.90, 1.42))
FLOORS = ((5.30, 7.65), (9.75, 12.10))
SMOKE = (-6.13, -4.77)                                       # the chimney on the side street
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": "#b7a58e", "prism": ("#b98aa0", "#c9a35c", "#94a89a", "#d0b48a"),
        "scene": {"shade": "#3f6156", "wall": "#4a3a30", "glow": "#a07842", "cloth": "#6d3b4c"}}
BRICKS = dict(high=0.12, long=0.36)


def band(r, x0, x1, y0, y1, seam=0.9):
    """A course of sandstone laid in the brick."""
    q = r.box(x0, y0, x1, y1)
    r.fill("#a58574", q)                                     # (the wall's own colour goes over this: amber on it makes red-brown)
    r.shade(q * r.noise(0.5, 0.2, 2), "#6d4a40", 0.4)
    r.shade(q * (((r.X - x0) / seam) % 1 < 0.02), INK, 0.5)
    r.light(r.box(x0, y1 - 0.03, x1, y1), "#ffffff", 0.35)
    r.shade(r.box(x0, y0 - 0.02, x1, y0 + 0.02), INK, 0.4)


def wall(r, mids, wide, side):
    """The brick on one street, 4.66 to 13.50, its stone bands and hoods."""
    M.brick(r, chance=0.45, **BRICKS)
    r.mottle(2.2, 1.6, 0.08, warm=False)
    r.at(0, FRONT0)
    r.shade(r.noise(1.1, 2.6, 3) ** 2, "#8a7468", 0.34)
    for y in (6.30, 7.65, 10.75):
        band(r, 0, wide, y, y + (0.26 if y == 7.65 else 0.20))
    for y in (8.35, 8.55):
        r.shade(r.box(0, y, wide, y + 0.12) * (0.6 + 0.4 * np.sign(np.sin(r.X * 34.9))), "#6f584a", 0.55)
    for x, w in mids:
        rad, d = w / 2 + 0.05, np.hypot(r.X - x, (r.Y - 12.10) * (1.0 if w < 2 else 1.35))
        up = r.Y > 12.10
        r.fill("#a58574", up * (d < rad))                    # a stone in the round of the arch, a shell cut in it
        a = np.arctan2(r.Y - 12.10, r.X - x)
        r.shade(up * (d < rad * 0.86) * (d > rad * 0.2) * (0.5 + 0.5 * np.sin(a * 18)), "#5f4036", 0.55)
        r.light(up * (d < rad * 0.86) * (d > rad * 0.2) * np.clip(-np.sin(a * 18), 0, 1), "#ffffff", 0.22)
        q = up * (d > rad) * (d < rad + 0.30)                # its ring: brick, stone, brick, stone
        r.fill("#a58574", q * ((a / (np.pi / 11)).astype(int) % 2 == 0))
        r.fill("#efe4d2", q * ((a / (np.pi / 11)).astype(int) % 2 == 1), 0.8)
        r.shade(q * ((a / (np.pi / 11)) % 1 < 0.07), INK, 0.5)
        r.shade(up * (np.abs(d - rad - 0.32) < 0.03) + up * (np.abs(d - rad) < 0.022), INK, 0.5)
        r.shade(r.box(x - w / 2 - 0.35, 12.02, x + w / 2 + 0.35, 12.10), INK, 0.5)
        for y0, _ in FLOORS:
            r.shade(r.box(x - w / 2, y0 - 0.45, x + w / 2, y0 - 0.14, soft=0.08), "#6d5a50", 0.4)
            M.run_off(r, x - w / 2, x + w / 2, y0 - 0.14, n=6, long=(0.3, 0.9), a=(0.25, 0.5))
    r.shade(ramp(r.Y, 12.9, 13.5), "#5d4a40", 0.55)
    r.shade(1 - ramp(r.Y, 4.66, 5.0), "#6d5a50", 0.32)
    if side:
        r.shade(r.box(15 - SMOKE[1], 4.6, 15 - SMOKE[1] + 0.35, 13.5, soft=0.2) + r.box(15 - SMOKE[0], 4.6, 15 - SMOKE[0] + 0.35, 13.5, soft=0.2), INK, 0.4)
        stairs(r)


def stairs(r):
    """Where the fire escape hung: a landing at each floor under four windows, the flight between them, the ladder down."""
    clean = np.zeros_like(r.X)
    a, b = 11.0, 18.6                                        # (along the wall from the corner)
    for y in (5.02, 9.47):
        clean = np.maximum(clean, r.box(a, y - 0.09, b, y + 0.05))
        clean = np.maximum(clean, r.box(a, y + 0.92, b, y + 1.00) * 0.9)
        clean = np.maximum(clean, r.box(a, y, b, y + 0.95) * (((r.X - a) / 0.19) % 1 < 0.28) * 0.8)
    for dy in (0.0, 0.92):
        clean = np.maximum(clean, r.line(12.35, 5.02 + dy, 17.2, 9.47 + dy, 0.13 if dy else 0.24))
    s = (r.X - 12.35) / 4.85
    on = (s > 0) * (s < 1) * (r.Y > 5.02 + 4.45 * s) * (r.Y < 5.94 + 4.45 * s)
    clean = np.maximum(clean, on * (((r.X - a) / 0.24) % 1 < 0.22) * 0.7)
    ring = np.clip(r.box(a - 0.25, 4.7, b + 0.25, 10.75, soft=0.5), 0, 1)
    r.shade(ring * (1 - clean), "#5f4c42", 0.34)
    r.light(clean, "#fff6e4", 0.72)
    for y in (4.93, 5.97, 9.38, 10.42):                      # its bolts
        for x in np.arange(a + 0.1, b, 1.24):
            r.fill("#4a2a1c", r.oval(x, y, 0.055, 0.055))
            r.drip(x, y, r.rng.uniform(0.35, 1.3), 0.10, "#8a4322", r.rng.uniform(0.55, 0.85))


def cornice(r):
    """Pressed tin, 7.5 x 0.78: a frieze of brackets and roses, the mould above."""
    lit, dark = mix(TIN, "#ffffff", 0.55), mix(TIN, "#2a2018", 0.75)
    r.fill(TIN)
    r.mottle(0.8, 0.3, 0.08)
    r.shade(r.box(0, 0.05, 7.5, 0.36), dark, 0.38)
    for k in range(8):
        x = 0.47 + 0.9375 * k
        r.fill(TIN, r.oval(x, 0.20, 0.12, 0.12))
        r.light(r.oval(x - 0.02, 0.22, 0.08, 0.08), "#ffffff", 0.4)
        r.shade(r.oval(x, 0.20, 0.035, 0.035), dark, 0.8)
        b = 0.9375 * k
        r.shade(r.box(b + 0.09, 0.03, b + 0.18, 0.37), dark, 0.75)
        r.fill(TIN, r.box(b - 0.09, 0.04, b + 0.09, 0.37))
        r.fill(lit, r.box(b - 0.09, 0.04, b - 0.05, 0.37), 0.8)
        r.shade(r.box(b - 0.09, 0.02, b + 0.09, 0.06), dark, 0.7)
    r.fill(lit, r.box(0, 0, 7.5, 0.035), 0.6)
    r.shade(r.box(0, 0.35, 7.5, 0.41), dark, 0.85)
    for k in range(38):
        r.shade(r.box(0.20 * k, 0.43, 0.20 * k + 0.08, 0.50), dark, 0.6)
    r.fill(lit, r.box(0, 0.52, 7.5, 0.55), 0.7)
    r.fill(lit, r.box(0, 0.70, 7.5, 0.78), 0.6)
    r.shade(r.box(0, 0.60, 7.5, 0.64), dark, 0.5)
    r.fill("#8a4a2a", r.noise(0.25, 0.08, 2) > 0.80, 0.6)
    for _ in range(16):
        r.drip(r.rng.uniform(0.1, 7.4), 0.70, r.rng.uniform(0.2, 0.6), r.rng.uniform(0.04, 0.10), "#5a4430", r.rng.uniform(0.25, 0.6))


def rough(r):
    """The corner pier: blocks left rough from the hammer."""
    M.stone(r, SAND)
    n = 7
    v = r.Y / r.mh * n
    r.shade(r.noise(0.10, 0.08, 3), SDARK, 0.55)
    r.light(ramp(v % 1, 0.45, 0.9) * r.noise(0.12, 0.10, 2), SLIT, 0.9)
    r.shade((v % 1 < 0.09) + (r.X < 0.03) + (r.X > r.mw - 0.03), INK, 0.65)
    r.shade((v % 1 > 0.09) * (v % 1 < 0.28), INK, 0.3)
    r.splash(0.4)


def over(r):
    r.fill(TRIM)
    r.mottle(0.6, 0.3, 0.08)
    for k in range(3):
        M.pane(r, 0.12 + 0.64 * k, 0.28, 0.74 + 0.64 * k, 1.02, seed=k * 1.9, warm=0.4)
    r.raised(0, 0.0, r.mw, 0.20, 0.03, lit=LIT, dark=DARK)
    r.gloom(0, 0, r.mw, r.mh, side=0.2, head=0.45, a=0.5)


def paint():
    a = M.Atlas(1024, seed=1896)
    a.add("brick", (1024, 104), (25.6, 2.6), lambda r: M.side_wall(r, **BRICKS), wrap=True)
    a.add("side", (1008, 296), (30.0, FRONT1 - FRONT0), lambda r: wall(r, [(15 - z, w) for z, w in ZS], 30.0, True), label="side street wall")
    a.add("front", (504, 296), (15.0, FRONT1 - FRONT0), lambda r: wall(r, [(x + 7.5, w) for x, w in XS], 15.0, False), label="main street wall")
    look = dict(bulk=0.68, glass=2.98, head=3.08)
    a.add("shop1", (150, 146), (3.70, 3.64), lambda r: M.display(r, LOOK, "steps", bars=(), **look), label="shop window")
    a.add("shop2", (176, 146), (4.46, 3.64), lambda r: M.display(r, LOOK, "cafe", **look), label="wide shop window")
    a.add("shop3", (86, 146), (2.08, 3.64), lambda r: M.display(r, LOOK, "drape", bars=(), **look), label="narrow shop window")
    a.add("shop4", (114, 146), (2.80, 3.64), lambda r: M.display(r, LOOK, "shelves", bars=(), **look), label="shop window")
    a.add("over", (88, 48), (2.14, 1.18), over, label="light over the doors")
    a.add("stair", (40, 140), (0.88, 3.34), lambda r: M.stair_door(r, DOOR, TRIM, "#8fb3a4", "#142420", high=2.38), label="door to the stairs")
    a.add("leaf", (44, 104), (0.98, 2.40), lambda r: M.leaf(r, DOOR, lit="#8fb3a4", dark="#142420"))
    for i, (w, warm) in enumerate(((("roller40",), 0), (("curtain+plant",), 0), (("slats+boxes",), 0), (("drapes+lamp",), 0.25), (("roller62+cat",), 0), (("curtain",), 0.1))):
        a.add("up%d" % (i + 1), (48, 84), (1.36, 2.35), lambda r, w=w, i=i, warm=warm: M.sash(r, TRIM, LIT, DARK, dress=w, seed=0.9 * i, warm=warm), label="window")
    a.add("tri1", (76, 84), (2.20, 2.35), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller34", "curtain+plant"), seed=6.6, twin=True), label="corner window")
    a.add("tri2", (76, 84), (2.20, 2.35), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("drapes+lamp", "drapes"), seed=8.1, warm=0.2, twin=True), label="corner window")
    a.add("cornice", (256, 27), (7.5, 0.78), cornice)
    a.add("sign", (220, 14), (7.25, 0.42), lambda r: M.board(r, "#e0d2b2", TRIM))
    M.indoors(a, 4.09, "#c9b9a4", "#4d3a48", px=24, first="gifts")
    a.add("rear", (52, 72), (1.25, 1.84), lambda r: M.rear_window(r))
    a.add("roof", (84, 84), (6.0, 6.0), M.roof)
    a.add("floor", (84, 64), (3.0, 2.25), lambda r: M.boards(r, "#7d5a36"))
    a.add("shelf", (92, 56), (2.6, 1.6), lambda r: M.shelf_unit(r, "#6d4f42"))
    a.add("counter", (72, 34), (2.1, 1.0), M.counter)
    a.add("step", (56, 36), (2.0, 1.25), M.step)
    a.add("mosaic", (96, 96), (2.9, 2.9), lambda r: M.mosaic(r, line="#6d3b4c"), label="tiles in the doorway")
    a.add("inwin", (90, 90), (3.9, 3.64), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (48, 48), (1.0, 1.0), lambda r: M.stone(r, SAND))
    a.add("course", (150, 12), (5.0, 0.26), lambda r: M.stone(r, SAND, block=1.25), label="sandstone course")
    a.add("rough", (30, 140), (0.68, 3.60), rough, label="corner pier")
    a.add("trim", (40, 24), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#6a4a30"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 15.0)
    k.show = 8
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, trim, wood, b, course = p["cream"].uv(), p["trim"].uv(), p["wood"].uv(), p["brick"], p["course"]
    side = b.uv(0.0, 0.0, 0.3, 2.4)
    H, G, VX, VZ, DOOR_H = 3.72, 0.10, 4.60, 12.10, 2.54
    foot = course.uv(0, 0, 0.6, 0.26)
    # --- the piers of both streets, on sandstone feet
    k.on("wall")
    for x0, x1 in ((W, -6.94), (-4.86, -4.42), (0.04, 0.50), (4.20, VX)):
        k.south(x0, x1, 0.72, H, S, b.uv(x0 + 7.5, 0, x1 + 7.5, 2.6))
        k.on("painted").south(x0, x1, 0.08, 0.72, S, foot)
        k.on("wall")
        for x, f, end in ((x0, k.west, W), (x1, k.east, VX)):
            if abs(x - end) > 0.01:
                f(S - G, S, 0.08, H, x, side, tint=0.7)
    for z0, z1 in ((11.66, VZ), (7.12, 7.64), (2.35, 3.14), (-1.64, 0.59)):
        k.on("wall").east(z0, z1, 0.72, H, E, b.uv(12.4 - z1 * 0.2, 0, 12.4 - z1 * 0.2 + z1 - z0, 2.6) if z1 - z0 < 1 else b.uv(3, 0, 3 + z1 - z0, 2.6))
        k.on("painted").east(z0, z1, 0.08, 0.72, E, foot)
        k.on("wall")
        k.south(E - 0.12, E, 0.08, H, z1, side, tint=0.7)
        k.north(E - 0.12, E, 0.08, H, z0, side, tint=0.7)
    # --- the windows
    k.on("painted")
    s1, s2, s3, s4 = (p["shop%d" % i].uv() for i in (1, 2, 3, 4))
    for a, c, uv in ((0.50, 4.20, s1), (-4.42, 0.04, s2), (-6.94, -4.86, s3)):
        k.south(a, c, 0.08, H, S - G, uv, vs=(0.2,))
    for a, c, uv in ((7.64, 11.66, flip(s2)), (3.14, 7.12, s1), (-4.44, -1.64, flip(s4))):
        k.east(a, c, 0.08, H, E - G, uv, vs=(0.2,))
    st = p["stair"].uv()                                     # the way up: two leaves under a stone hood
    k.east(0.59, 1.47, 0.08, 3.44, E - 0.12, st)
    k.east(1.47, 2.35, 0.08, 3.44, E - 0.12, flip(st))
    k.box(E, E + 0.21, 3.43, 3.69, 0.41, 2.53, course.uv(0, 0, 2.1, 0.26), "EUDSN")
    k.box(E, E + 0.30, 0.0, 0.08, 0.40, 2.54, p["step"].uv(), "EUSN")
    k.on("wall")                                             # the plain end of it
    low = [(z, 1.40, 1.45, 3.10) for z in (-7.20, -10.10, -12.90)]
    for y0, y1, lo in ((0.08, 1.45, 0.0), (1.45, 3.10, 0.6), (3.10, H, 0.0)):
        k.side_facade(b, N, -4.44, y0, y1, E, low if y0 == 1.45 else (), oz=S - 14, oy=y0 - lo)
    for z, w, y0, y1 in low:
        k.bay("E", p["rear"].uv(), z, w, y0, y1, E, reveal=side, head=foot)
        k.on("painted").box(E, E + 0.12, y0 - 0.14, y0, z - 0.80, z + 0.80, cream, "EUSN")
        k.on("wall")
    # --- the cut-in corner: glass on one hand, two doors standing open, the rough stone pier
    k.on("painted")
    k.east(VZ, S - G, 0.08, H, VX, s4, vs=(0.2,))
    k.south(VX, 4.98, 0.08, H, VZ, trim)
    k.south(7.12, E, 0.08, H, VZ, trim)
    k.south(4.98, 7.12, DOOR_H, H, VZ, p["over"].uv())
    for x in (5.03, 7.07):
        k.door_leaf(x, VZ - 1.02, VZ - 0.04, 0.10, 2.50, p["leaf"].uv(), edge=wood)
    k.up(VX, E, VZ, S, FL, p["mosaic"].uv())
    k.recess = (VX, E, VZ)
    k.down(VX, E, VZ, S, H, p["tin"].uv())
    k.thin = True
    ro = p["rough"]
    k.box(E - 0.72, E, 0.08, 0.88, S - 0.72, S, ro.uv(0, 0, 0.68, 0.51), "NSEWU")
    k.box(E - 0.66, E - 0.03, 0.88, H, S - 0.66, S - 0.03, ro.uv(0, 0.51, 0.68, 3.60), "NSEW")
    k.thin = False
    # --- the beam, the blank boards, the stone courses
    k.wrap(H, 3.97, 0.07, p["trim"], n=(1, 2), top=False)
    k.wrap(3.97, 4.40, 0.05, p["sign"], n=(2, 4), top=False, under=False)
    k.wrap(4.40, 4.66, 0.14, course, n=(3, 6))
    k.wrap(8.91, 9.11, 0.12, course, n=(3, 6))
    k.small = True
    for y0, _ in FLOORS:
        k.wrap(y0 - 0.14, y0, 0.10, course, n=(3, 6))
    k.small = False
    # --- two floors of windows
    k.on("wall").facade(p["front"], W, E, FRONT0, FRONT1, S, [(x, w, y0, y1) for y0, y1 in FLOORS for x, w in XS], oy=FRONT0, cut_y=(9.0,))
    k.side_facade(p["side"], N, S, FRONT0, FRONT1, E, [(z, w, y0, y1) for y0, y1 in FLOORS for z, w in ZS], oz=S, oy=FRONT0, cut_y=(9.0,))
    for f, (y0, y1) in enumerate(FLOORS):
        for way, mids, at in (("S", XS, S), ("E", ZS, E)):
            for i, (c, w) in enumerate(mids):
                n = (i * 5 + f * 7 + (3 if way == "E" else 0) + i * i) % 11
                uv = p["up%d" % (n % 6 + 1)].uv() if w < 2 else p["tri%d" % (1 + (f + (way == "E")) % 2)].uv()
                k.bay(way, flip(uv) if n % 2 else uv, c, w, y0, y1, at, reveal=side, head=foot if f == 0 else None, over=0.10)
    # --- the chimney on the side street, through the cornice and up
    z0, z1 = SMOKE
    k.on("wall").box(E, E + 0.30, FRONT0, 13.80, z0, z1, b.uv(2, 0, 3.4, 2.6), "ENS", uvs={"N": side, "S": side}, vs=(0.5,))
    k.box(E - 0.02, E + 0.30, PARA, 15.30, z0, z1, b.uv(2, 0.5, 3.4, 1.6), "EWNS", uvs={"N": side, "S": side})
    k.on("painted").box(E - 0.08, E + 0.36, 15.30, 15.42, z0 - 0.07, z1 + 0.07, cream, "EWNSUD")
    # --- the cornice, the stepped crest over the corner
    c = p["cornice"]
    k.wrap(13.42, 13.80, 0.16, c, 0.0, 0.38, n=(2, 4), top=False)
    k.wrap(13.80, PARA, 0.58, c, 0.40, 0.78, n=(2, 4), top=False)
    k.up(W, E + 0.58, S - 0.28, S + 0.58, PARA, p["roof"].uv(0, 0, 6, 0.9))
    k.up(E - 0.28, E + 0.58, N, S - 0.28, PARA, p["roof"].uv(0, 0, 0.9, 6))
    for x0, back, y0, y1 in ((3.40, 4.10, PARA, 15.06), (5.00, 2.50, 15.18, 15.44)):
        o = E + 0.05
        k.on("wall")
        k.box(x0, o, y0, y1, S - 0.37, S + 0.05, b.uv(1, 0.2, 1 + o - x0, 0.2 + y1 - y0), "SNWE", uvs={"W": side, "E": b.uv(5, 0.2, 5.42, 0.2 + y1 - y0)})
        k.box(E - 0.37, o, y0, y1, S - back, S - 0.37, b.uv(6, 0.2, 5.6 + back, 0.2 + y1 - y0), "EWN", uvs={"N": side})
        k.on("painted")
        k.box(x0 - 0.08, E + 0.13, y1, y1 + 0.12, S - 0.42, S + 0.13, course.uv(0, 0, 4, 0.26), "SNEWUD")
        k.box(E - 0.42, E + 0.13, y1, y1 + 0.12, S - back - 0.08, S - 0.42, course.uv(0, 0, 4, 0.26), "NEWUD", uvs={"N": cream, "U": cream, "D": cream})
    # --- the blank side, the roof with its stair, the alley
    k.party(HIGH, PARA, cheek=3.6, sides="W")
    k.top(ROOF, HIGH, PARA, cells=(3, 5), east=PARA)
    k.on("wall").north(E - 0.28, E, HIGH, PARA, N, side)
    k.box(-4.80, -2.40, ROOF, 14.50, -4.00, -0.40, b.uv(0, 0, 3.0, 1.2), "NSEW")
    k.on("painted").box(-4.88, -2.32, 14.50, 14.60, -4.08, -0.32, p["roof"].uv(0, 0, 2.5, 3.8), "NSEWU", uvs={q: cream for q in "NSEW"})
    k.alley(HIGH, (-2.35, 1.60, 2.38), low=[(2.60, 1.50, 1.25, 2.80, "rear"), (5.40, 1.15, 1.40, 2.80, "rear")], floor2=4.4,
            up=[(x, 1.30, y, y + 2.0, "rear") for y in (5.30, 9.75) for x in (4.60, 0.40, -3.90)])
    k.on("painted").door_leaf(-1.63, N + 0.36, N + 1.68, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-3.40, -1.30, 1.0))
    u = p["step"]
    k.east(N, S, -0.45, 0.08, E, u.uv(0, 0, u.mw, 0.3))
    k.up(E - 0.20, E, N, S - 0.2, 0.08, u.uv(0, 0, 0.2, u.mh))
    k.up(-3.15, -1.55, N, N + 0.34, FL, u.uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.35, E - 0.35, 4.17, N + 0.34, S - 0.34
    k.room(x0, x1, top, z0, z1, tile=(4, 8), ceil=(4, 8), sides="W")
    k.room_end(x0, x1, FL, top, z0, [(-2.35, 1.60, FL, 2.38), (2.60, 1.50, 1.25, 2.80), (5.40, 1.15, 1.40, 2.80)])
    for cx, w, lo, hi in ((2.60, 1.50, 1.25, 2.80), (5.40, 1.15, 1.40, 2.80)):
        k.south(cx - w / 2, cx + w / 2, lo, hi, z0 - 0.02, p["rear"].uv())
    iw, back, a = p["inwin"], VZ - 0.12, VX - 0.10
    for i, (l, r) in enumerate(((x0, -4.64), (-4.64, 0.27), (0.27, a))):
        k.north(l, r, FL, H, z1, flip(iw.uv()) if i % 2 else iw.uv())
    k.room_end(x0, a, H, top, z1, way="north")
    k.west(back, z1, FL, H, a, iw.uv(0, 0, 2.6, iw.mh))
    k.room_end(back, z1, H, top, a, way="west")
    k.room_end(a, x1, FL, top, back, [(6.05, 2.14, FL, DOOR_H)], way="north")
    k.down(4.98, 7.12, back, VZ, DOOR_H, wood)
    for x, f in ((4.98, k.east), (7.12, k.west)):
        f(back, VZ, FL, DOOR_H, x, wood)
    for i, (l, r) in enumerate(((7.38, back), (2.90, 7.38), (-4.70, -1.40))):
        k.west(l, r, FL, H, x1, flip(iw.uv()) if i % 2 else iw.uv())
        k.room_end(l, r, H, top, x1, way="west")
    rm = p["room"]
    k.west(-1.40, 2.90, FL, top, x1, rm.uv(0, 0, 4.30, rm.mh), vs=(0.25,))
    k.west(-8.2, -4.70, FL, top, x1, rm.uv(1, 0, 4.50, rm.mh), vs=(0.25,))
    k.west(z0, -8.2, FL, top, x1, flip(rm.uv()), vs=(0.25,))
    sh, ct = p["shelf"], p["counter"]
    k.island(-6.04, -5.06, 1.08, -0.10, 8.50, ct.uv(), ct.uv(0, 0, 0.9, 1.0), ct.uv(0, 0.90, 2.1, 0.99))
    for x in (3.10, -1.10):
        for z in (4.20, -2.00):
            k.island(x - 0.425, x + 0.425, 1.68, z - 2.30, z + 2.30, sh.uv(), sh.uv(0, 0, 0.8, 1.6), wood)
    k.thin = True
    for x in (-2.40, 2.40):
        for z in (-4.40, 1.60, 7.60):
            k.box(x - 0.12, x + 0.12, 0.08, top, z - 0.12, z + 0.12, trim, "NSEW")
    k.thin = False
    k.partition(x0, x1, top, -8.2, (-2.20, 2.40, 2.52), thick=0.22)
    return k


if __name__ == "__main__":
    n = M.build_set(BASE, (30,), paint, shape, WALL, ("front", "side", "brick"), HIGH, PARA,
                    "Main Street kit, painted: the striped corner of 1896, its side street on its left. `wall` takes the game's tint; outside 2 "
                    "surfaces, its room 1 in a part of its own (`inside`), one 1024-wide image painted by its script.",
                    mirror=True, west=True, plugs=((-7.50, -7.16, 0.08, 4.45, -1.17, -0.23),),
                    far={"jut": 0.58, "lip": 0.2, "faces": 2, "size": (512, 256), "crest": [(3.4, 7.55, PARA, 15.18, -0.37, 0.1), (7.13, 7.55, PARA, 15.18, -4.1, -0.37), (5.0, 7.55, 15.18, 15.56, -0.37, 0.1)]})
    M.pictures(n, 30, 15.5, 15.0, ("front", "back", "in", -6.05), side=-1)
