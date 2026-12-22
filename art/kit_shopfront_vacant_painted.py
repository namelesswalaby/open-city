"""Main Street's shop front kit, painted: `kit_shopfront_vacant`, the empty one (7.50 m wide, two storeys, 8.75 m).

1892, dusty brown brick, grey-green paint nobody has touched for years. Brown paper in the windows, a card with nothing on
it yet, the front door locked with the post still coming through it, a sheet of plywood where an upstairs window was.
The door on the alley is shut too, so there is no room inside: nothing to see into, no see-through version, and its
windows stay dark at night.
Drops into the old model's place: same outside, doors, floor and solid.

Run with:  python3 art/build.py kit_shopfront_vacant_painted
Writes kit_shopfront_vacant_painted and _20_painted, a _far of each, their records, the image and two pictures. Brushes
and shared shape: art/lib/oc_painter_main.py.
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

BASE = "kit_shopfront_vacant"
WALL = "#8d6d5c"
TRIM, LIT, DARK = "#56635b", "#a3aea2", "#1c2320"
DOOR = "#5f3a30"
LIME = "#c4bca8"
W0, FRONT0, ROOF, HIGH, PARA = -3.75, 4.16, 7.88, 8.20, 8.75
XS = (-2.30, 0.0, 2.30)
BARE = "#b7ab94"                                             # wood and primer where the paint has gone
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "under": BARE}


def wall(r):
    """The brick upstairs, 7.5 x 4.4 m from 4.16: soot, a gutter that leaked down one side, bricks gone from a corner."""
    M.brick(r, tone="#dcd6cc")
    r.mottle(1.3, 1.2, 0.12, warm=False)
    r.at(W0, FRONT0)
    for x in XS:
        q = r.box(x - 0.70, 7.31, x + 0.70, 7.62)
        r.shade(q * ((r.X - x + 0.7) % 0.10 < 0.02), "#6d5a50", 0.7)
        M.run_off(r, x - 0.6, x + 0.6, 4.82, n=7, long=(0.3, 0.6), a=(0.35, 0.65))
        r.shade(r.box(x - 0.62, 4.56, x + 0.62, 4.82, soft=0.06), "#6d5a50", 0.45)
    r.shade(r.box(-3.75, 7.92, 3.75, 7.97), "#4a3a34", 0.55)
    r.light(r.box(-3.75, 7.97, 3.75, 8.03), "#ffffff", 0.25)
    q = np.clip(1 - np.abs(r.X - 3.15 - 0.10 * np.sin(r.Y * 3)) / (0.20 + 0.10 * (8.4 - r.Y)), 0, 1)          # the leak: black, then green
    r.shade(q, "#3a332e", 0.75)
    r.fill("#8a9a70", q * (r.noise(0.25, 0.5, 3) > 0.52) * (r.Y < 7.2), 0.55)
    r.shade(ramp(r.Y, 7.6, 8.5), "#6d5a50", 0.55)
    r.shade(r.noise(0.8, 1.8, 3) ** 2, "#6d5a50", 0.42)
    for x, y in ((-3.60, 4.62), (-3.44, 4.72), (-3.62, 4.82), (-3.30, 4.52), (1.30, 6.30)):                  # holes where bricks were
        r.fill("#3d302b", r.box(x, y, x + 0.28, y + 0.085), 0.9)
        r.light(r.box(x, y - 0.015, x + 0.28, y + 0.004), "#ffffff", 0.35)


def cornice(r):
    """The plain cornice, 7.5 m: paint coming off in plates, one board slipped."""
    r.fill(TRIM)
    r.mottle(0.7, 0.3, 0.10)
    r.shade(r.box(0, 0.36, 7.5, 0.42), DARK, 0.8)
    r.fill(LIT, r.box(0, 0.62, 7.5, 0.68), 0.45)
    r.fill(BARE, (r.noise(0.28, 0.14, 3) > 0.60), 0.85)
    r.shade((np.abs(r.noise(0.28, 0.14, 3) - 0.60) < 0.015), INK, 0.35)
    for x in (1.6, 3.9, 5.7):
        r.shade(r.box(x, 0, x + 0.025, 0.72), INK, 0.7)
    for _ in range(14):
        r.drip(r.rng.uniform(0.2, 7.3), 0.66, r.rng.uniform(0.2, 0.6), r.rng.uniform(0.04, 0.1), DARK, r.rng.uniform(0.3, 0.6))


def band(r):
    """The band over the shop: the last name was taken down and painted over, and the paint did not match."""
    r.fill(mix(TRIM, DARK, 0.25))
    r.mottle(0.9, 0.3, 0.09)
    r.fill(mix(TRIM, LIT, 0.22), r.box(0.55, 0.08, r.mw - 0.85, r.mh - 0.07))
    r.chips(BARE, 1.0, much=0.70, size=0.10)
    r.shade(ramp(r.Y, r.mh * 0.7, r.mh), INK, 0.4)
    for _ in range(9):
        r.drip(r.rng.uniform(0.1, r.mw), r.mh, r.rng.uniform(0.2, 0.45), 0.06, INK, r.rng.uniform(0.2, 0.45))


def papered(r, card):
    M.display(r, LOOK, "kraft", bulk=0.70, glass=2.72, head=2.86, bars=(), transom="plain")
    if card:                                                 # a card in the window with nothing on it
        x0, x1, y0, y1 = 0.32, 1.42, 1.42, 2.14
        r.shade(r.box(x0 + 0.03, y0 - 0.04, x1 + 0.03, y1 - 0.03), INK, 0.45)
        r.fill("#e4dcc4", r.box(x0, y0, x1, y1))
        r.fill("#9d3f30", r.box(x0 + 0.04, y1 - 0.12, x1 - 0.04, y1 - 0.05))
        r.fill("#9d3f30", r.box(x0 + 0.04, y0 + 0.05, x1 - 0.04, y0 + 0.08))
        for x in (x0, x1):
            r.fill("#cdbb84", r.box(x - 0.05, y1 - 0.04, x + 0.05, y1 + 0.05), 0.9)
    q = r.box(0, 0.72, r.mw, 2.72)
    r.shade(q * r.noise(0.4, 0.8, 3) ** 2, "#6d6250", 0.4)    # dust on the glass


def shut(r):
    """The front door, 1.44 x 2.30 m: locked, papered, a brass slot with something still in it."""
    r.fill(DARK)
    r.fill(TRIM, r.box(0.0, 0.0, 0.08, 2.3) + r.box(1.36, 0, 1.44, 2.3) + r.box(0, 2.22, 1.44, 2.3))
    M_ = r.box(0.09, 0.02, 1.35, 2.21)
    r.fill(DOOR, M_)
    r.mottle(0.4, 0.8, 0.10)
    q = r.box(0.27, 1.12, 1.17, 2.02)
    r.fill("#a88558", q)
    r.shade(q * r.noise(0.3, 0.4, 3) ** 2, STAIN, 0.6)
    r.gleam(q, 0.27, 1.12, 0.90, 0.90, tint="#cfe3df")
    r.raised(0.27, 1.12, 1.17, 2.02, 0.035, sunk=True, lit="#a87862", dark="#1d0e0a", a=0.7)
    r.raised(0.27, 0.22, 1.17, 0.82, 0.05, sunk=True, lit="#a87862", dark="#1d0e0a", a=0.6)
    r.fill("#c8a049", r.box(0.54, 0.92, 0.90, 1.02))
    r.fill("#1d0e0a", r.box(0.58, 0.95, 0.86, 0.985))
    r.fill("#eee7d2", r.poly([(0.62, 0.965), (0.82, 0.975), (0.80, 0.90), (0.64, 0.885)]))
    r.fill("#c8a049", r.oval(1.24, 1.02, 0.035, 0.035))
    r.fill("#8d9089", r.box(1.19, 1.20, 1.33, 1.24))         # a hasp and its padlock
    r.fill("#b9954a", r.box(1.22, 1.09, 1.30, 1.18))
    r.chips(BARE, r.Y < 0.9, much=0.70, size=0.08)
    r.splash()
    r.gloom(0, 0, 1.44, 2.3, side=0.12, head=0.3, a=0.5)


def ply(r):
    """Plywood over a window, nailed: weathered grey along the grain, a corner lifting."""
    r.fill("#a48a63")
    r.mottle(0.08, 1.2, 0.12)
    r.fill("#8f8c80", r.noise(0.12, 1.6, 3) ** 1.5, 0.75)
    r.shade(r.box(0, 1.12, 1.22, 1.14), INK, 0.8)
    for x in (0.05, 0.42, 0.80, 1.17):
        for y in (0.06, 1.06, 1.20, 2.20):
            r.shade(r.oval(x, y, 0.022, 0.022), INK, 0.8)
            r.drip(x, y, r.rng.uniform(0.15, 0.5), 0.04, "#6b3a1f", 0.55)
    r.raised(0, 0, 1.22, 2.26, 0.03, a=0.5)


def paint():
    a = M.Atlas(512, seed=1892)
    a.add("brick", (512, 96), (12.8, 2.4), M.side_wall, wrap=True)
    a.add("front", (284, 168), (7.5, 4.4), wall)
    a.add("shop1", (108, 168), (2.07, 3.39), lambda r: papered(r, False))
    a.add("shop2", (94, 168), (1.79, 3.39), lambda r: papered(r, True))
    a.add("shut", (74, 118), (1.44, 2.30), shut)
    a.add("stair", (52, 168), (1.05, 3.39), lambda r: M.stair_door(r, DOOR, TRIM, "#a87862", "#1d0e0a"))
    a.add("leaf", (44, 104), (0.96, 2.26), lambda r: M.leaf(r, "#6d6152", lit="#a89a84", dark="#231d16"))
    a.add("ply", (52, 96), (1.22, 2.26), ply)
    a.add("up1", (52, 102), (1.12, 2.2), lambda r: M.sash(r, TRIM, LIT, DARK, lites=(2, 2), dress=("roller58",), seed=1.3))
    a.add("up2", (52, 102), (1.12, 2.2), lambda r: (M.sash(r, TRIM, LIT, DARK, lites=(2, 2), dress=("bare",), seed=3.1),
                                                 r.fill("#0c1011", r.poly([(0.16, 1.40), (0.44, 1.32), (0.50, 1.72), (0.30, 1.98), (0.14, 1.80)]), 0.9)))
    a.add("cornice", (284, 28), (7.5, 0.72), cornice)
    a.add("sign", (240, 16), (7.2, 0.46), band)
    a.add("rear", (52, 82), (1.18, 2.2), lambda r: M.rear_window(r))
    a.add("roof", (84, 84), (6.0, 6.0), M.roof)
    a.add("step", (56, 36), (2.0, 1.25), M.step)
    a.add("cream", (40, 40), (1.0, 1.0), lambda r: M.stone(r, LIME, stains=0.6))
    a.add("trim", (40, 24), (1.0, 0.6), lambda r: (M.swatch(TRIM, edge=0.04)(r), r.chips(BARE, 1.0, much=0.70, size=0.10)))
    a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#6d6152"))
    p = a.paint()
    a.sheet.lamps = [q for q in a.sheet.lamps if not any(q is z for z in a.sheet.shop)]      # an empty shop lights nothing
    a.sheet.shop = []
    return p, a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    W, E, N, S = k.W, k.E, k.N, k.S
    b, cream, trim, wood = p["brick"], p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    side = b.uv(0.0, 0.0, 0.3, 2.3)
    H, VZ, G = 3.47, S - 1.10, S - 0.11
    # --- the street: papered windows, the locked door between them, the door to the flat
    left, right = (-3.35, -1.27), (0.17, 1.94)
    k.piers(((W, -3.35), (1.94, 2.30), (3.35, E)), H)
    k.entry(left, right, VZ, G, H, 2.38, p["shop1"], p["shop2"], trim, cheek2=flip(p["shop1"].uv(0.95, 0, 1.94, 3.39)), over=p["shop1"].uv(0.1, 2.36, 1.5, 3.39))
    k.south(-1.27, 0.17, 0.08, 2.38, VZ, p["shut"].uv())
    k.south(2.30, 3.35, 0.08, H, S - 0.12, p["stair"].uv())
    k.box(W, E, H, 3.69, S - 0.12, S + 0.05, trim, "SDEW")
    k.south(W, E, 3.69, 4.16, S + 0.02, trim)
    k.box(-3.60, 3.60, 3.69, 4.15, S + 0.02, S + 0.05, p["sign"].uv(), "SEW", uvs={"E": trim, "W": trim})
    k.box(W, E, 4.16, 4.26, S, S + 0.13, cream, "SUDEW")
    # --- upstairs: one boarded, one with its blind down, one with a hole in it
    k.on("wall").facade(p["front"], W, E, 4.26, 8.45, S, [(x, 1.12, 4.95, 7.15) for x in XS[1:]], oy=FRONT0, cut_y=(7.6,))
    k.on("painted")
    for i, x in enumerate(XS):
        if i == 0:
            k.small = True
            k.box(x - 0.61, x + 0.61, 4.92, 7.18, S, S + 0.07, p["ply"].uv(), "SEWUD", uvs={q: wood for q in "EWUD"})
            k.box(x - 0.65, x + 0.65, 4.81, 4.92, S, S + 0.13, cream, "SUDEW")
            k.box(x - 0.66, x + 0.66, 7.18, 7.31, S, S + 0.12, cream, "SUDEW")
            k.small = False
        else:
            uv = p["up1" if (i + turn) % 2 else "up2"].uv()
            k.window(uv, x, 1.12, 4.95, 7.15, S, back=0.14, reveal=side, sill=cream, head=cream, out=0.13, high=0.14, hood=0.16)
    c = p["cornice"]
    k.box(W, E, 8.05, 8.41, S, S + 0.06, trim, "SDEW", uvs={"S": c.uv(0, 0, 7.5, 0.36)})
    k.box(W, E, 8.41, PARA, S, S + 0.40, trim, "SDEW", uvs={"S": c.uv(0, 0.37, 7.5, 0.72)})
    k.up(W, E, S - 0.28, S + 0.40, PARA, p["roof"].uv(0, 0, 6, 0.7))
    k.thin = True
    for x in (-3.2, -1.6, 0.0, 1.6, 3.2):
        k.box(x - 0.09, x + 0.09, 8.09, 8.41, S + 0.06, S + 0.30, trim, "SDEW")
    k.thin = False
    # --- the sides, the roof, the alley and its shut door
    k.party(HIGH, PARA, cheek=3.0)
    k.top(ROOF, HIGH, PARA)
    k.alley(HIGH, (-1.65, 1.15, 2.28), up=[(x, 1.10, 4.95, 6.95, "rear") for x in (-1.65, 1.65)])
    k.on("painted").north(-2.225, -1.075, 0.08, 2.28, N + 0.14, p["leaf"].uv())
    k.ground(rear=(-2.40, -0.90, 0.90))
    k.up(-2.23, -1.07, N, N + 0.14, FL, p["step"].uv())
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30, 20), paint, shape, WALL, ("front", "brick"), HIGH, PARA,
                "Main Street kit, painted: the empty shop of 1892. `wall` takes the game's tint; outside 2 surfaces and no room, both "
                "doors shut, one image painted by its script.", far={"jut": 0.40, "lip": 0.4}, block=(-2.225, -1.075, 0.0, 2.28, 0.28))
    M.pictures(BASE + "_painted", 30, 8.8, 7.5, ("front", "back"))
