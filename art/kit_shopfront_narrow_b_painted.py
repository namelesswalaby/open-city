"""Main Street's shop front kit, painted: `kit_shopfront_narrow_b`, the Italianate (7.50 m wide, two tall storeys,
cornice 10.11 m, its crown 11.01 m).

1884, the oldest front on the street: a cast-iron shop front in oxblood with gold on the capitals, three round-headed
windows under stone hoods. Somebody painted the brick cream, and it has been coming off since: the red shows through in
sheets under the sills and by the downpipe. Its flaw: a bracket fell off the cornice and left its shape. The side walls
were never painted. `wall` is the paint on the front, so the game's tint repaints the front and leaves the sides brick.

Run with:  python3 art/build.py kit_shopfront_narrow_b_painted
Writes kit_shopfront_narrow_b_painted, _20_painted and _25_painted, a _far of each, their records, the image and two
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

BASE = "kit_shopfront_narrow_b"
WALL = "#c9bd9a"
TRIM, LIT, DARK = "#6a2f2a", "#bf8a68", "#250f0d"
GOLD = "#cfa24b"
DOOR = "#2f4a44"
LIME = "#d8d0bd"
W0, FRONT0, ROOF, HIGH, PARA = -3.75, 4.31, 9.18, 9.50, 10.11
XS = (-2.30, 0.0, 2.30)
WIDE, SILL, SPRING, TOP = 1.16, 5.15, 7.57, 8.30
BRACKETS = (-3.35, -2.25, -1.12, 0.0, 1.12, 2.25, 3.35)
GONE = 5                                                     # the bracket that fell
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": "#8f8a7c", "scene": {"shade": "#8a3b30", "wall": "#4a4034", "glow": "#a87f4a"}}


def wall(r):
    """The painted brick upstairs, 7.5 x 5.0 m from 4.31, and the red coming through."""
    M.brick(r, tone="#efebe0", joint="#e2dccd", tints=("#e4dfd2", "#f6f2e8", "#e9e3d5", "#dcd6c8"), vary=0.02)
    r.mottle(1.4, 1.2, 0.07, warm=False)
    r.at(W0, FRONT0)
    bed = (r.Y % 0.10) < 0.018
    lift = r.noise(0.55, 0.9, 4) + 0.30 * r.noise(0.10, 0.07, 2)
    low = 0.0
    for x in XS:                                             # it goes first where the water runs: under the sills
        low = np.maximum(low, r.box(x - 0.75, 4.35, x + 0.75, 5.05, soft=0.45))
    low = np.maximum(low, 0.9 * r.box(3.25, 4.3, 3.75, 9.3, soft=0.25))
    low = np.maximum(low, 0.8 * r.box(-3.75, 8.4, 3.75, 9.3, soft=0.5))
    d = lift + 0.42 * low
    off = ramp(d, 1.02, 1.05)
    red = np.where(bed, 1.0, 0.0)
    r.shade(ramp(d, 0.97, 1.03) * (1 - off), "#8a7a62", 0.55)          # the lifted edge
    r.fill("#a9654e", off)
    r.fill("#8c4f3f", off * (r.noise(0.32, 0.10, 1) > 0.55), 0.7)
    r.fill("#c3ab93", off * red, 0.7)
    for x in XS:
        M.run_off(r, x - 0.66, x + 0.66, 5.02, n=6, long=(0.3, 0.6), a=(0.25, 0.5))
        r.shade(r.box(x - 0.72, 4.72, x + 0.72, 4.98, soft=0.06), "#6d5a50", 0.42)
        rad = np.sqrt((r.X - x) ** 2 + (r.Y - SPRING) ** 2)
        r.shade((r.Y > SPRING - 0.3) * (1 - ramp(np.abs(rad - 0.86), 0.0, 0.16)), "#6d5a50", 0.32)
    r.shade(ramp(r.Y, 8.5, 9.3), "#6d5a50", 0.5)
    r.shade(r.noise(0.6, 1.8, 3) ** 2, "#8a7a62", 0.30)
    r.shade(1 - ramp(r.Y, 4.5, 4.8), "#6d5a50", 0.3)


def cornice(r):
    """The wooden cornice, 7.5 m: panels between the brackets below, a run of dentils, the mould above."""
    r.fill(TRIM)
    r.mottle(0.7, 0.3, 0.08)
    for a, b in zip(BRACKETS, BRACKETS[1:]):
        x0, x1 = a + 3.75 + 0.17, b + 3.75 - 0.17
        r.raised(x0, 0.07, x1, 0.36, 0.035, sunk=True, lit=LIT, dark=DARK, a=0.6)
        r.frame(x0 + 0.06, 0.12, x1 - 0.06, 0.31, 0.018, GOLD)
    x = BRACKETS[GONE] + 3.75                                # bare wood where the bracket was, and two bolts
    r.fill("#8b7355", r.box(x - 0.11, 0.0, x + 0.11, 0.53) * (0.7 + 0.3 * (r.noise(0.03, 0.4, 2) > 0.5)))
    r.shade(r.box(x - 0.13, 0.0, x - 0.10, 0.53) + r.box(x + 0.10, 0, x + 0.13, 0.53), DARK, 0.8)
    for y in (0.14, 0.40):
        r.fill("#1f1512", r.oval(x, y, 0.028, 0.028))
        r.drip(x, y, 0.25, 0.05, "#6b3a1f", 0.6)
    for k in range(50):
        r.fill(mix(TRIM, LIT, 0.4), r.box(0.04 + 0.15 * k, 0.42, 0.12 + 0.15 * k, 0.50) * (np.abs(r.X - x) > 0.13))
    r.shade(r.box(0, 0.53, 7.5, 0.58), DARK, 0.7)
    r.fill(GOLD, r.box(0, 0.62, 7.5, 0.65), 0.8)
    r.fill(LIT, r.box(0, 0.76, 7.5, 0.83), 0.55)
    r.chips("#a08d70", r.Y > 0.5, much=0.74, size=0.10)
    for _ in range(12):
        r.drip(r.rng.uniform(0.2, 7.3), 0.76, r.rng.uniform(0.2, 0.5), r.rng.uniform(0.03, 0.08), DARK, r.rng.uniform(0.25, 0.5))


def crown(r):
    """The raised middle of the cornice, 2.7 x 0.9 m: a panel for a date nobody remembers, a fan over it."""
    r.fill(TRIM)
    r.mottle(0.4, 0.3, 0.08)
    r.raised(0.05, 0.05, 2.65, 0.68, 0.04, lit=LIT, dark=DARK, a=0.5)
    r.fill("#d9cba6", r.box(0.52, 0.16, 2.18, 0.56))
    r.mottle(0.3, 0.2, 0.08)
    r.frame(0.48, 0.12, 2.22, 0.60, 0.035, GOLD)
    for s in (0.28, 2.42):
        r.fill(GOLD, r.oval(s, 0.36, 0.13, 0.13), 0.9)
        r.fill(TRIM, r.oval(s, 0.36, 0.08, 0.08))
        r.fill(GOLD, r.oval(s, 0.36, 0.035, 0.035))
    r.fill(LIT, r.box(0, 0.80, 2.7, 0.86), 0.5)
    r.chips("#a08d70", 1.0, much=0.78, size=0.10)
    for _ in range(6):
        r.drip(r.rng.uniform(0.2, 2.5), 0.72, r.rng.uniform(0.2, 0.5), 0.06, DARK, 0.4)


def column(r):
    """A cast-iron column, 0.30 x 3.66 m: a panelled foot, flutes, a gilt capital."""
    r.fill(TRIM)
    for k in range(4):
        x = 0.055 + 0.063 * k
        r.shade(r.box(x - 0.012, 0.78, x + 0.012, 3.12), DARK, 0.75)
        r.light(r.box(x + 0.014, 0.78, x + 0.028, 3.12), LIT, 0.55)
    r.raised(0.04, 0.08, 0.26, 0.62, 0.03, sunk=True, lit=LIT, dark=DARK, a=0.6)
    for y in (0.68, 0.76, 3.12, 3.40):
        r.fill(mix(TRIM, LIT, 0.45), r.box(0, y, 0.3, y + 0.05))
        r.shade(r.box(0, y - 0.03, 0.3, y), DARK, 0.6)
    r.fill(GOLD, r.box(0, 3.19, 0.3, 3.38))
    for k in range(5):
        r.shade(r.oval(0.03 + 0.06 * k, 3.25, 0.014, 0.07), "#5d3a16", 0.8)
    r.chips("#8f8a7c", r.Y < 0.9, much=0.68, size=0.07)
    r.splash(0.35)


def paint():
    a = M.Atlas(512, seed=1884)
    red = dict(tone="#97594a", joint="#b5a08c", tints=("#874c3e", "#a56755", "#7a4437", "#9d6a56"))
    a.add("brick", (512, 96), (12.8, 2.4), lambda r: M.side_wall(r, **red), wrap=True)
    a.add("front", (284, 188), (7.5, 5.0), wall)
    a.add("shop1", (106, 164), (2.20, 3.66), lambda r: M.display(r, LOOK, "cafe", bulk=0.68, glass=2.80, head=2.95, bars=(), transom="lead"))
    a.add("shop2", (90, 164), (1.80, 3.66), lambda r: M.display(r, LOOK, "slats", bulk=0.68, glass=2.80, head=2.95, bars=(), transom="lead"))
    a.add("stair", (56, 164), (1.22, 3.66), lambda r: M.stair_door(r, DOOR, TRIM, "#86a596", "#0f1a18", high=2.36))
    a.add("leaf", (42, 100), (0.96, 2.26), lambda r: M.leaf(r, DOOR, lit="#86a596", dark="#0f1a18"))
    head = dict(lites=(2, 2), arch=0.58, meet=0.46)
    a.add("up1", (52, 126), (1.16, 3.0), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("drapes",), seed=0.5, warm=0.15, **head))
    a.add("up2", (52, 126), (1.16, 3.0), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("roller52+cat",), seed=2.3, **head))
    a.add("up3", (52, 126), (1.16, 3.0), lambda r: M.sash(r, TRIM, LIT, DARK, dress=("curtain+plant",), seed=4.4, **head))
    a.add("cornice", (284, 32), (7.5, 0.83), cornice)
    a.add("crown", (108, 36), (2.7, 0.9), crown)
    a.add("column", (16, 164), (0.30, 3.66), column)
    a.add("sign", (180, 14), (7.1, 0.48), lambda r: M.board(r, mix(TRIM, DARK, 0.3), GOLD))
    a.add("room", (140, 92), (5.88, 4.0), lambda r: M.room_wall(r, paint="#a9b39a", wood="#4c3526"))
    a.add("rear", (44, 82), (1.18, 2.60), lambda r: M.rear_window(r))
    a.add("roof", (76, 76), (6.0, 6.0), M.roof)
    a.add("floor", (76, 58), (3.0, 2.25), lambda r: M.boards(r, "#7a5230"))
    a.add("tin", (52, 52), (2.4, 2.4), M.ceiling)
    a.add("counter", (64, 32), (2.1, 0.98), lambda r: M.counter(r, wood="#5a3222", top="#8d5a35"))
    a.add("step", (48, 32), (2.0, 1.25), M.step)
    a.add("inwin", (50, 90), (2.0, 3.66), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (36, 36), (1.0, 1.0), lambda r: M.stone(r, LIME))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#4c3526"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    k.brick_role = "painted"
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, trim, wood = p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    VZ, G = S - 1.15, S - 0.09
    # --- the iron front: two windows, the way in, the door to the flat, five columns
    left, right = (-3.70, -1.24), (0.14, 2.08)
    d1, d2 = (p["shop2"], p["shop1"]) if turn == 1 else (p["shop1"], p["shop2"])
    k.entry(left, right, VZ, G, 3.74, 2.38, d1, d2, trim, turned=(False, turn == 2))
    k.south(2.08, 3.70, 0.08, 3.74, S - 0.16, p["stair"].uv())
    k.door_leaf(0.03, VZ - 1.02, VZ - 0.06, 0.10, 2.34, p["leaf"].uv(), edge=wood)
    c = p["column"]
    k.thin = True                                            # they cast no shade on the glass
    for x in (-3.60, -1.32, 0.22, 2.08, 3.60):
        k.box(x - 0.14, x + 0.14, 0.08, 3.62, S - 0.20, S, c.uv(0, 0, 0.30, 3.54), "SEW", uvs={"E": c.uv(0, 0, 0.2, 3.54), "W": c.uv(0, 0, 0.2, 3.54)})
    k.thin = False
    k.on(k.brick_role)
    for f, x in ((k.west, W), (k.east, E)):                  # the side walls' ends beside the iron
        k.south(x if x < 0 else 3.70, -3.70 if x < 0 else x, 0.08, 3.62, S - 0.10, p["brick"].uv(0, 0, 0.05, 2.3))
    k.on("painted").box(W, E, 3.61, 3.83, S - 0.14, S + 0.07, trim, "SDEW")
    k.south(W, E, 3.83, 4.31, S + 0.01, trim)
    k.box(-3.57, 3.57, 3.83, 4.29, S + 0.01, S + 0.04, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.31, 4.51, S, S + 0.08, cream, "SUDEW")
    # --- upstairs: round heads under stone hoods
    front = p["front"]
    k.on("wall").facade(front, W, E, 4.51, 9.31, S, [(x, 1.60, SILL, TOP) for x in XS], oy=FRONT0, cut_y=(SILL, TOP))
    paint = front.uv(0.05, 2.0, 0.35, 4.4)
    for i, x in enumerate(XS):
        k.small = True
        k.round_head(front, x, WIDE, SILL, SPRING, TOP, S, x - 0.80, x + 0.80, back=0.16, ox=W, oy=FRONT0, n=8, reveal=paint)
        k.on("painted")
        k.south(x - WIDE / 2, x + WIDE / 2, SILL, SPRING + WIDE / 2, S - 0.16, p["up%d" % ((i + turn) % 3 + 1)].uv())
        k.hood(cream, x, 0.62, SPRING, S, thick=0.17, out=0.15, n=8, drop=0.36)
        k.box(x - 0.11, x + 0.11, 8.13, 8.44, S + 0.13, S + 0.21, cream, "SDEWU")
        k.box(x - 0.71, x + 0.71, 4.98, SILL, S, S + 0.16, cream, "SDEW")
        k.up(x - 0.71, x + 0.71, S - 0.16, S + 0.16, SILL, cream)
        k.small = False
    # --- the cornice, its brackets and its crown
    c = p["cornice"]
    k.box(W, E, 9.28, 9.81, S, S + 0.30, trim, "SDEW", uvs={"S": c.uv(0, 0, 7.5, 0.53)})
    k.box(W, E, 9.81, 10.11, S, S + 0.68, trim, "SDEW", uvs={"S": c.uv(0, 0.53, 7.5, 0.83)})
    k.up(W, E, S - 0.28, S + 0.68, 10.11, p["roof"].uv(0, 0, 6, 0.9))
    col = p["column"].uv(0, 0, 0.30, 0.66)
    k.small = True
    for i, x in enumerate(BRACKETS):
        if i != GONE:
            k.box(x - 0.10, x + 0.10, 9.42, 9.81, S + 0.30, S + 0.62, trim, "SDEW", uvs={"S": col})
            k.box(x - 0.08, x + 0.08, 9.14, 9.42, S, S + 0.44, trim, "SDEWU", uvs={"S": col})
    k.small = False
    cr = p["crown"]
    k.box(-1.35, 1.35, 10.11, 10.84, S - 0.05, S + 0.38, trim, "SNEWU", uvs={"S": cr.uv(0, 0, 2.7, 0.74)})
    k.box(-1.05, 1.05, 10.84, 11.01, S - 0.05, S + 0.44, cr.uv(0.3, 0.72, 2.4, 0.9), "SNUDEW")
    # --- the sides, the roof, the alley
    k.party(HIGH, PARA, cheek=3.2)
    k.top(ROOF, HIGH, PARA)
    k.alley(HIGH, (-1.65, 1.15, 2.28), up=[(x, 1.10, 5.20, 7.60, "rear") for x in (-1.65, 1.65)], floor2=4.35)
    k.on("painted").door_leaf(-1.15, N + 0.29, N + 1.23, 0.10, 2.26, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-2.40, -0.90, 0.90))
    k.up(-2.23, -1.07, N, N + 0.28, FL, p["step"].uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.29, E - 0.29, 4.10, N + 0.28, S - 0.28
    k.room(x0, x1, top, z0, z1)
    k.room_end(x0, x1, FL, top, z0, [(-1.65, 1.15, FL, 2.28)])
    k.entry_inside(left, right, VZ, z1, 3.74, top, 2.38, x0, x1)
    ct = p["counter"]
    k.island(1.40, 2.80, 1.08, -1.10, 5.10, ct.uv(), ct.uv(0, 0, 1.4, 0.98), ct.uv(0, 0.89, 2.1, 0.97))
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30, 25, 20), paint, shape, WALL, ("front",), HIGH, 10.11,
                "Main Street kit, painted: the Italianate of 1884. `wall`, the paint on its front, takes the game's tint; outside 2 "
                "surfaces, its room 1 in a part of its own (`inside`), one 512 x 512 image painted by its script.",
                far={"jut": 0.60, "lip": 0.2, "crest": [(-1.35, 1.35, 10.11, 11.0, -0.05, 0.42)]})
    M.pictures(BASE + "_painted", 30, 11.0, 7.5, ("front", "back", "in", -0.55))
