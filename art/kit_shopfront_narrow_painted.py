"""Main Street's shop front kit, painted: `kit_shopfront_narrow`, the red one (7.50 m wide, two storeys, cornice 8.75 m).

1895, soft red brick under a pressed-tin cornice in bottle green. The three windows upstairs are a flat: a blind half
down, a lamp on, a fern. Its flaw: the wall settled at the west end and cracked down from the sill, and somebody pushed
pale mortar into it. Drops into the old model's place: same outside, doors, floor and solid.

Run with:  python3 art/build.py kit_shopfront_narrow_painted
Writes kit_shopfront_narrow_painted, _20_painted and _25_painted, a _far of each, their records, the image
(art/data/kit_shopfront_narrow_painted_sheet.png) and two pictures. The three depths have their windows dressed
differently. Brushes and shared shape: art/lib/oc_painter_main.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_painter_main as M
from oc_painter_main import FL, INK, SOOT, STAIN, flip, mix, ramp

BASE = "kit_shopfront_narrow"
WALL = "#9c5c49"
TRIM, LIT, DARK = "#2f5143", "#7d9f89", "#15241f"
DOOR = "#7a3428"
LIME = "#d3cab4"
W0, FRONT0, ROOF, HIGH, PARA = -3.75, 4.08, 7.75, 8.20, 8.75
XS = (-2.25, 0.0, 2.25)
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "scene": {"shade": "#3d5c4c"}}


def wall(r):
    """The brick upstairs, 7.5 x 4.67 m from 4.08: a corbelled band, bricks on end over the windows, weather, the crack."""
    M.brick(r)
    r.mottle(1.5, 1.2, 0.09, warm=False)
    r.at(W0, FRONT0)
    for x in XS:                                             # bricks stood on end over each window
        q = r.box(x - 0.72, 6.95, x + 0.72, 7.38)
        r.fill("#e9e2d8", q, 0.55)
        r.shade(q * ((r.X - x + 0.72) % 0.10 < 0.02), "#6d5a50", 0.7)
        r.shade(r.box(x - 0.72, 6.93, x + 0.72, 6.97), "#5a4a42", 0.5)
    for k in range(47):                                      # dogtooth under the cornice
        a = W0 + 0.08 + k * 0.16
        r.shade(r.box(a, 7.60, a + 0.08, 7.72), "#4a3a34", 0.65)
        r.light(r.box(a + 0.08, 7.60, a + 0.16, 7.72), "#ffffff", 0.25)
    r.shade(r.box(-3.75, 7.72, 3.75, 7.76), "#4a3a34", 0.4)
    r.shade(r.box(-3.75, 7.56, 3.75, 7.60), "#4a3a34", 0.55)
    for x in XS:
        M.run_off(r, x - 0.66, x + 0.66, 4.84, n=5, long=(0.35, 0.75), a=(0.3, 0.6))
        r.shade(r.box(x - 0.64, 4.60, x + 0.64, 4.84, soft=0.06), "#6d5a50", 0.42)
        M.run_off(r, x - 0.60, x + 0.60, 7.0, n=2, long=(0.5, 1.0), a=(0.2, 0.4))
    r.shade(ramp(r.Y, 7.5, 8.6), "#6d5a50", 0.45)
    r.shade(r.noise(0.8, 1.8, 3) ** 2, "#8a7468", 0.35)
    M.crack(r, -1.55, 7.50, 9, way=1)
    M.crack(r, -2.70, 4.80, 6, way=-1)
    r.shade(1 - ramp(r.Y, 4.08, 4.45), "#6d5a50", 0.35)


def cornice(r):
    """Pressed tin, 7.5 m: the frieze with its panels below, the mould above, paint going where water sits."""
    r.fill(TRIM)
    r.mottle(0.7, 0.3, 0.08)
    for k in range(8):
        a = 0.14 + k * 0.85 + 0.22
        r.raised(a, 0.07, a + 0.55, 0.33, 0.03, sunk=True, lit=LIT, dark=DARK, a=0.6)
        r.fill(mix(TRIM, LIT, 0.35), r.oval(a + 0.275, 0.20, 0.15, 0.07))
        r.shade(r.oval(a + 0.285, 0.185, 0.09, 0.04), DARK, 0.5)
    r.shade(r.box(0, 0.34, 7.5, 0.40), DARK, 0.8)
    r.fill(LIT, r.box(0, 0.44, 7.5, 0.47), 0.7)
    r.shade(r.box(0, 0.50, 7.5, 0.53), DARK, 0.6)
    r.fill(LIT, r.box(0, 0.70, 7.5, 0.78), 0.55)
    r.chips("#9a8f7c", r.Y > 0.40, much=0.78, size=0.10)
    r.fill("#8a4a2a", (r.noise(0.16, 0.08, 2) > 0.80) * (r.Y > 0.40), 0.7)
    for _ in range(12):
        r.drip(r.rng.uniform(0.2, 7.3), 0.72, r.rng.uniform(0.2, 0.6), r.rng.uniform(0.03, 0.08), "#4a2f20", r.rng.uniform(0.25, 0.6))


def sign(r):
    """The board over the shop, blank: every shop's own name hangs on it."""
    r.fill(mix(TRIM, DARK, 0.25))
    r.mottle(1.2, 0.3, 0.07)
    r.frame(0.05, 0.04, r.mw - 0.05, r.mh - 0.04, 0.03, "#c2a052")
    r.shade(ramp(r.Y, r.mh - 0.14, r.mh), INK, 0.4)
    for _ in range(8):
        r.drip(r.rng.uniform(0.1, r.mw), r.mh, r.rng.uniform(0.15, 0.4), 0.05, INK, r.rng.uniform(0.15, 0.35))


def paint():
    a = M.Atlas(512, seed=1895)
    a.add("brick", (512, 96), (12.8, 2.4), M.side_wall, wrap=True)
    a.add("front", (284, 176), (7.5, 4.67), wall)
    a.add("shop1", (112, 172), (2.05, 3.40), lambda r: M.display(r, LOOK, "shelves", bars=(), transom="prism"))
    a.add("shop2", (100, 172), (1.80, 3.40), lambda r: M.display(r, LOOK, "drape", bars=(), transom="prism"))
    a.add("stair", (54, 172), (1.06, 3.40), lambda r: M.stair_door(r, DOOR, TRIM, "#c98d62", "#2a130d"))
    a.add("leaf", (44, 104), (0.96, 2.26), lambda r: M.leaf(r, DOOR))
    a.add("up1", (52, 96), (1.08, 2.0), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(2, 2), dress=("roller46",), seed=0.3))
    a.add("up2", (52, 96), (1.08, 2.0), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(2, 2), dress=("curtain+lamp",), seed=2.0, warm=0.35))
    a.add("up3", (52, 96), (1.08, 2.0), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(2, 2), dress=("roller18+plant",), seed=4.1))
    a.add("cornice", (284, 32), (7.5, 0.78), cornice)
    a.add("sign", (200, 16), (7.2, 0.48), sign)
    a.add("room", (150, 96), (5.88, 3.76), lambda r: M.room_wall(r))
    a.add("rear", (52, 72), (1.18, 1.94), lambda r: M.rear_window(r))
    a.add("roof", (84, 84), (6.0, 6.0), M.roof)
    a.add("floor", (84, 64), (3.0, 2.25), M.boards)
    a.add("tin", (60, 60), (2.4, 2.4), M.ceiling)
    a.add("shelf", (88, 60), (2.6, 1.7), M.shelf_unit)
    a.add("counter", (64, 32), (2.1, 0.96), M.counter)
    a.add("step", (56, 36), (2.0, 1.25), M.step)
    a.add("inwin", (56, 92), (2.0, 3.4), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (40, 40), (1.0, 1.0), lambda r: M.stone(r, LIME))
    a.add("trim", (40, 24), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#6d4a2c"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, cream, trim, wood = p["brick"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.3)
    VZ, G = S - 1.10, S - 0.07
    # --- the street: brick piers, two windows, the way in, the door to the flat
    left, right = (-3.35, -1.25), (0.15, 1.94)
    k.piers(((W, -3.35), (1.94, 2.30), (3.35, E)), 3.48)
    d1, d2 = (p["shop2"], p["shop1"]) if turn == 1 else (p["shop1"], p["shop2"])
    k.entry(left, right, VZ, G, 3.48, 2.38, d1, d2, trim, turned=(False, turn == 2))
    k.south(2.30, 3.35, 0.08, 3.48, S - 0.12, p["stair"].uv())
    k.door_leaf(0.03, VZ - 1.02, VZ - 0.06, 0.10, 2.36, p["leaf"].uv(), edge=wood)
    # --- the beam, the blank board, the stone course
    k.box(W, E, 3.48, 3.69, S - 0.12, S + 0.04, trim, "SDEW")
    k.south(W, E, 3.69, 4.16, S + 0.02, trim)
    k.box(-3.60, 3.60, 3.69, 4.15, S + 0.02, S + 0.045, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.16, 4.28, S, S + 0.08, cream, "SUDEW")
    # --- upstairs
    front = p["front"]
    k.on("wall").facade(front, W, E, 4.20, 8.42, S, [(x, 1.08, 4.95, 6.95) for x in XS], oy=FRONT0, cut_y=(7.6,))
    k.on("painted")
    for i, x in enumerate(XS):
        k.window(p[("up1", "up2", "up3")[(i + turn) % 3]].uv(), x, 1.08, 4.95, 6.95, S, back=0.13, reveal=side, sill=cream, head=cream, out=0.10, high=0.12, hood=0.20)
        k.box(x - 0.11, x + 0.11, 6.95, 7.25, S + 0.08, S + 0.12, cream, "SDEWU")
    # --- the cornice: frieze, mould, brackets
    c = p["cornice"]
    k.box(W, E, 8.02, 8.40, S, S + 0.15, trim, "SDEW", uvs={"S": c.uv(0, 0, 7.5, 0.38)})
    k.box(W, E, 8.40, 8.78, S, S + 0.50, trim, "SDEW", uvs={"S": c.uv(0, 0.40, 7.5, 0.78)}, us=())
    k.up(W, E, S - 0.28, S + 0.50, 8.78, p["roof"].uv(0, 0, 6, 0.8))
    for i in range(9):
        x = -3.40 + 0.85 * i
        k.box(x - 0.07, x + 0.07, 8.06, 8.40, S + 0.15, S + 0.34, trim, "SDEW")
    k.on("wall").north(W, E, ROOF, PARA, S - 0.28, b.uv(0, 0, 7.5, 1.0), tint=0.85)
    # --- the sides, the roof, the alley
    k.party(HIGH, PARA, cheek=3.0)
    k.top(ROOF, HIGH, ROOF)
    k.alley(HIGH, (-1.40, 1.15, 2.28), low=[(1.45, 1.10, 1.25, 2.65, "rear")], up=[(-1.60, 1.02, 4.95, 6.65, "rear"), (1.60, 1.02, 4.95, 6.65, "rear")])
    k.on("painted")
    k.door_leaf(-0.88, N + 0.29, N + 1.23, 0.10, 2.26, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-2.20, -0.60, 0.90))
    k.up(-1.98, -0.82, N, N + 0.28, FL, p["step"].uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.29, E - 0.29, 3.86, N + 0.28, S - 0.28
    k.room(x0, x1, top, z0, z1, bay=5.88)
    k.room_end(x0, x1, FL, top, z0, [(-1.40, 1.15, FL, 2.28), (1.45, 1.10, 1.25, 2.65)])
    k.south(0.90, 2.0, 1.25, 2.65, z0 - 0.02, p["rear"].uv())
    k.entry_inside(left, right, VZ, z1, 3.48, top, 2.38, x0, x1)
    sh, ct = p["shelf"], p["counter"]
    k.island(1.675, 2.525, 1.04, 2.10, 6.90, ct.uv(), ct.uv(0, 0, 0.7, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    for z in (5.50, -1.50):
        k.island(-1.975, -1.225, 1.78, z - 2.10, z + 2.10, sh.uv(), sh.uv(0, 0, 0.75, 1.7), wood)
    k.partition(x0, x1, top, -7.50, (-0.50, 1.85, 2.38))
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30, 25, 20), paint, shape, WALL, ("front", "brick"), HIGH, 8.78,
                "Main Street kit, painted: the red two-storey front of 1895. `wall` takes the game's tint; outside 2 surfaces, "
                "its room 1 in a part of its own (`inside`), one 512 x 512 image painted by its script.", far={"jut": 0.50, "lip": 0.6})
    M.pictures(BASE + "_painted", 30, 8.8, 7.5, ("front", "back", "in", -0.55))
