"""Main Street's shop front kit, painted: `kit_shopfront_narrow_c`, the one in a metal coat (7.50 m wide, two storeys,
9.15 m).

A brick front of the 1890s that was given a sheet-aluminium face, a flat canopy and slanting glass in 1962, when Main
Street was afraid of the shopping centre. Its flaw: the top right panel fell off, so the old red bricks and one round
window look out again, with a sheet of cardboard in the broken pane. `wall` is the metal, so the game's tint paints
the coat and leaves the bricks alone.

Run with:  python3 art/build.py kit_shopfront_narrow_c_painted
Writes kit_shopfront_narrow_c_painted, _20 and _25, the same with see-through shop windows (..._painted_glass), a _far of
each, their records, the image and pictures. The three depths have their windows dressed differently. The slanting window
is not square to the street, so the kit gives it no shelf: it is put in here (window_shelf). Brushes and shared shape:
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

BASE = "kit_shopfront_narrow_c"
WALL = "#94aaa3"
TRIM, LIT, DARK = "#8f999b", "#e2e8e5", "#30383a"
DOOR = "#bf5a3a"
SLAB = "#23393b"
W0, FRONT0, ROOF, HIGH, PARA = -3.75, 4.05, 8.28, 8.60, 9.15
HOLE = (1.05, 3.55, 5.15, 9.05)                              # where the panel was
RIBS = (-3.45, -2.85, -2.25, -1.65, -1.05, -0.45, 0.15, 0.75)
LOW = (1.35, 1.95, 2.55, 3.15)
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "slab": "#7c7f78", "chip": "#d6cfbd", "scene": {"shade": "#3f7f7c", "wall": "#5a4a36", "glow": "#a07a4a", "cloth": "#b9523a"}}


def coat(r):
    """The aluminium, 7.5 x 5.0 m from 4.05: folded sheet, a joint half way up, sixty years of rain and one ladder."""
    r.fill("#e9ecea")
    r.mottle(1.6, 1.6, 0.05, warm=False)
    r.at(W0, FRONT0)
    f = ((r.X + 3.45) / 0.60) % 1.0                          # one fold between two ribs: light rolls across it
    r.shade((0.5 + 0.5 * np.cos((f - 0.30) * 6.283)) ** 2, "#77858a", 0.22)
    r.light(np.clip(1 - np.abs(f - 0.68) / 0.10, 0, 1), "#ffffff", 0.45)
    r.shade((np.abs(f - 0.5) < 0.012).astype(np.float32), "#59666a", 0.45)
    r.shade((np.minimum(f, 1 - f) < 0.10).astype(np.float32) * (f < 0.5), "#4d5a5e", 0.55)
    for y in (6.55,):
        r.shade(r.box(-3.75, y - 0.025, 3.75, y), "#3f4a4d", 0.7)
        r.light(r.box(-3.75, y, 3.75, y + 0.03), "#ffffff", 0.4)
    for x in np.arange(-3.60, 3.8, 0.60):                    # screws, each with its small tear
        for y in (4.20, 6.42, 6.70, 8.88):
            r.shade(r.oval(x, y, 0.028, 0.028), "#3f4a4d", 0.8)
            if r.rng.uniform() < 0.55:
                r.drip(x, y, r.rng.uniform(0.15, 0.55), 0.05, "#8a6a4e", r.rng.uniform(0.2, 0.5))
    for _ in range(16):
        r.drip(r.rng.uniform(-3.7, 3.7), 9.05, r.rng.uniform(0.5, 2.2), r.rng.uniform(0.06, 0.16), "#66706e", r.rng.uniform(0.15, 0.35))
    for x, y, a in ((-1.9, 5.3, 0.30), (0.4, 7.4, 0.22), (-3.0, 7.9, 0.2)):     # dents
        r.shade(r.oval(x, y, a, a * 0.7, 0.8), "#59666a", 0.45)
        r.light(r.oval(x + a * 0.35, y - a * 0.35, a * 0.5, a * 0.3, 0.8), "#ffffff", 0.45)
    r.shade(1 - ramp(r.Y, 4.05, 4.7), "#6d6a5a", 0.35)
    q = 1 - ramp(np.maximum(1.05 - r.X, 5.15 - r.Y), 0.0, 0.22)                 # rust along the torn edge
    r.shade(q * (r.noise(0.12, 0.2, 2) ** 1.5) * (r.Y > 5.0), "#8a5230", 0.7)


def old(r):
    """What was under it, 2.5 x 3.9 m from (1.05, 5.15): bricks that have not been washed since 1962."""
    M.brick(r, tone="#965543", joint="#b8a48e", tints=("#85493a", "#a5644f", "#783f33", "#a06c56"), vary=0.05)
    r.at(1.05, 5.15)
    q = r.noise(0.7, 0.5, 3)
    r.fill("#c7b79a", ramp(q, 0.62, 0.72) * 0.35)            # old glue and whitewash
    rad = np.sqrt((r.X - 2.20) ** 2 + (r.Y - 7.29) ** 2)
    r.fill("#cfc6b0", (r.Y > 7.1) * (rad > 0.56) * (rad < 0.74))
    r.shade((r.Y > 7.1) * (np.abs(rad - 0.75) < 0.02), INK, 0.6)
    r.shade((r.Y > 7.1) * (np.abs(rad - 0.57) < 0.03), INK, 0.45)
    for k in range(7):
        a = np.pi * (k + 0.5) / 7
        r.shade(r.line(2.20 + 0.56 * np.cos(a), 7.29 + 0.56 * np.sin(a), 2.20 + 0.74 * np.cos(a), 7.29 + 0.74 * np.sin(a), 0.018), INK, 0.4)
    for y in (5.65, 7.15, 8.55):                             # bolts of the frame that held the metal, weeping rust
        r.shade(r.box(1.05, y - 0.06, 3.55, y - 0.02), INK, 0.45)
        for x in (1.30, 1.55, 2.95, 3.35):
            r.fill("#3a2016", r.oval(x, y - 0.10, 0.03, 0.03))
            r.drip(x, y - 0.10, r.rng.uniform(0.4, 0.9), 0.07, "#6b3a1f", 0.65)
    r.gloom(1.05, 5.15, 3.55, 9.05, side=0.22, head=0.30, a=0.55)
    M.run_off(r, 1.6, 2.8, 5.40, n=4, long=(0.1, 0.25))


def attic(r):
    """The window that came back: old green paint, a blind in rags, cardboard where a pane was."""
    M.sash(r, "#66735c", "#a9b096", "#1c211a", lites=(2, 2), dress=("roller34",), seed=3.3, arch=0.56, meet=0.48)
    r.fill("#a8855a", r.box(0.60, 0.14, 1.02, 1.10))
    r.fill("#cbb488", r.box(0.60, 0.56, 1.02, 0.61), 0.8)
    r.shade(r.box(0.60, 1.02, 1.02, 1.10), INK, 0.35)
    r.shade(r.noise(0.3, 0.6, 3) ** 2, "#b9ad92", 0.30)
    r.fill("#1f2623", r.poly([(0.16, 1.60), (0.34, 1.60), (0.26, 2.05)]), 0.85)


def canopy(r):
    """The canopy's edge, 7.5 x 0.44 m, blank: three grooves and a cream band for whoever hangs a name on it."""
    r.fill(TRIM)
    r.fill("#dcd5c0", r.box(0, 0.10, 7.5, 0.36))
    r.mottle(1.2, 0.2, 0.06)
    for y in (0.03, 0.07, 0.39):
        r.shade(r.box(0, y, 7.5, y + 0.018), DARK, 0.7)
        r.light(r.box(0, y + 0.018, 7.5, y + 0.032), "#ffffff", 0.4)
    for _ in range(11):
        r.drip(r.rng.uniform(0.1, 7.4), 0.44, r.rng.uniform(0.15, 0.4), 0.06, "#6d6a5a", r.rng.uniform(0.2, 0.45))
    r.fill("#8a4a2a", (r.noise(0.2, 0.05, 2) > 0.80) * (r.Y < 0.10), 0.7)


def soffit(r):
    """Under the canopy, 3.75 x 1.5 m: white sheet, two round lights that are always on."""
    r.fill("#cfcdc0")
    r.mottle(0.8, 0.5, 0.08)
    for k in range(8):
        r.shade(r.box(0.47 * k, 0, 0.47 * k + 0.02, 1.5), INK, 0.4)
    for x in (0.94, 2.82):
        r.light(r.oval(x, 0.75, 0.75, 0.6, 0.9), "#ffe3a8", 0.55)
        r.fill("#8f999b", r.oval(x, 0.75, 0.20, 0.20))
        r.fill("#fff1c8", r.oval(x, 0.75, 0.165, 0.165))
    r.shade(r.noise(0.5, 0.4, 2) ** 3, "#8a6a4e", 0.4)


def slab(r):
    """Black glass slabs on the piers, 0.5 x 3.43 m, one of them cracked."""
    r.fill(SLAB)
    for k in range(8):
        y = 0.45 * k
        r.shade(r.box(0, y - 0.012, 0.5, y + 0.012), "#0d1718", 0.8)
        r.light(r.poly([(0.0, y + 0.10), (0.5, y + 0.34), (0.5, y + 0.42), (0.0, y + 0.20)]), "#a9cfcb", 0.22)
    r.fill("#bcd0cb", r.line(0.10, 1.05, 0.30, 1.22, 0.012) + r.line(0.30, 1.22, 0.42, 1.12, 0.012) + r.line(0.30, 1.22, 0.24, 1.33, 0.010), 0.7)
    r.splash(0.3)


def paint():
    a = M.Atlas(512, seed=1962)
    red = dict(tone="#8f5a4a", joint="#ab9884", tints=("#7f4e40", "#9d6855", "#744538", "#966a58"))
    a.add("brick", (512, 88), (12.8, 2.4), lambda r: M.side_wall(r, **red), wrap=True)
    a.add("front", (264, 176), (7.5, 5.0), coat)
    a.add("old", (92, 144), (2.5, 3.9), old)
    a.add("attic", (48, 102), (1.12, 2.4), attic)
    shop = dict(bulk=0.52, glass=3.02, head=3.10, transom="none", base="chips")
    a.add("shop1", (46, 150), (1.0, 3.43), lambda r: M.display(r, LOOK, "modern", bars=(), **shop))
    a.add("shop2", (136, 150), (3.28, 3.43), lambda r: M.display(r, LOOK, "modern", bars=(0.5,), **shop))
    a.add("shop3", (136, 150), (3.28, 3.43), lambda r: M.display(r, LOOK, "steps", bars=(0.5,), **shop))
    a.add("over", (56, 50), (1.36, 1.2), lambda r: M.pane(r, 0.0, 0.0, 1.36, 1.2, seed=1.2, warm=0.5))
    a.add("stair", (50, 150), (1.12, 3.43), lambda r: M.stair_door(r, DOOR, TRIM, "#eba07c", "#4a1d10", high=2.36))
    a.add("leaf", (42, 100), (0.96, 2.26), lambda r: M.leaf(r, DOOR, lit="#eba07c", dark="#4a1d10", glass=(0.12, 0.93)))
    a.add("canopy", (240, 16), (7.5, 0.44), canopy)
    a.add("soffit", (72, 30), (3.75, 1.5), soffit)
    a.add("slab", (18, 112), (0.5, 3.43), slab)
    M.indoors(a, 3.76, "#c8b98a", "#6f7f78", tin=False, stock=False)
    a.add("rear", (44, 74), (1.18, 2.2), lambda r: M.rear_window(r))
    a.add("roof", (70, 70), (6.0, 6.0), M.roof)
    a.add("floor", (64, 64), (3.0, 3.0), M.checks)
    a.add("counter", (60, 30), (2.1, 0.96), lambda r: M.counter(r, wood="#3f7f7c", top="#d6cfbd"))
    a.add("step", (44, 30), (2.0, 1.25), M.step)
    a.add("inwin", (56, 84), (2.0, 3.43), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (34, 34), (1.0, 1.0), lambda r: M.stone(r, "#b9b2a0"))
    a.add("trim", (36, 22), (1.0, 0.6), M.swatch(TRIM, edge=0.04))
    a.add("wood", (24, 24), (0.7, 0.7), M.swatch("#6a4a34"))
    return a.paint(), a.sheet


def window_shelf(k):
    """Behind the slanting glass: the shelf and three things on it, made the way the kit makes them for a square window."""
    base = k.open_up

    def open_up():
        base()
        for i, w in enumerate(k.windows):
            if not 0.9 < w["out"][2] < 0.99:
                continue
            k.panes[i] = ("pane_front_2", k.panes[i][1])

            def put(pts, uv, tint=1.0):
                """pts: (along, up, how far in)"""
                k.quad([tuple(w["o"] * (1, 0, 1) + w["hat"] * s - w["out"] * d + np.array((0, y, 0))) for s, y, d in pts], uv, tint)
            L, y, far = w["long"], w["y0"], 0.45
            put([(0, y, 0.02), (L, y, 0.02), (L, y, far), (0, y, far)], k.p["cream"].uv())
            put([(L, FL, far), (0, FL, far), (0, y, far), (L, y, far)], k.p["wood"].uv())
            for (slot, gw, gh, gd), spot in zip((M.SLOTS[1], M.SLOTS[2], M.SLOTS[3]), (0.20, 0.50, 0.80)):
                g, n, at, d0, d1, hw, top = k.p["goods0 " + slot], len(k.quads), L * spot, 0.13, 0.13 + gd, gw / 2, y + gh
                end = g.uv(0, 0, gd, gh)
                k.small = True
                put([(at - hw, y, d0), (at + hw, y, d0), (at + hw, top, d0), (at - hw, top, d0)], g.uv())
                put([(at + hw, y, d1), (at - hw, y, d1), (at - hw, top, d1), (at + hw, top, d1)], g.uv())
                put([(at - hw, y, d1), (at - hw, y, d0), (at - hw, top, d0), (at - hw, top, d1)], end, 0.85)
                put([(at + hw, y, d0), (at + hw, y, d1), (at + hw, top, d1), (at + hw, top, d0)], end, 0.85)
                put([(at - hw, top, d0), (at + hw, top, d0), (at + hw, top, d1), (at - hw, top, d1)], g.uv(0, gh - 0.08, gw, gh))
                k.small = False
                for q in range(n, len(k.quads)):             # where the other two sets have the same box
                    for j in (1, 2):
                        k.p["goods%d %s" % (j, slot)].uv()
                    k.swaps[q] = [tuple(b - a for a, b in zip(g.rect[:2], k.p["goods%d %s" % (j, slot)].rect[:2])) for j in (1, 2)]
    k.open_up = open_up


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    k.brick_role = "painted"
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, trim, wood = p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    H, HEAD, DZ, G = 3.51, 2.39, S - 1.35, S - 0.16
    # --- the street: black glass piers, a slip of window, the slanting one, the door to the flat
    sl = p["slab"].uv()
    k.on("painted")
    for a, b in ((W, -3.31), (2.06, 2.26), (3.35, E)):
        k.south(a, b, 0.08, H, S, sl)
        for x, f in ((a, k.west), (b, k.east)):
            if abs(x) < 3.7:
                f(S - 0.18, S, 0.08, H, x, sl, tint=0.8)
    d1, d2 = p["shop1"], p["shop3" if turn == 1 else "shop2"]
    k.south(-3.31, -2.32, 0.08, H, G, d1.uv(), vs=(0.2,))
    k.east(DZ, G, 0.08, H, -2.32, flip(d1.uv()), vs=(0.2,))
    uv = flip(d2.uv()) if turn == 2 else d2.uv()
    a, b = (-0.98, DZ), (2.08, S - 0.18)
    k.face((a[0], 0.08, a[1]), (b[0] - a[0], 0, b[1] - a[1]), (0, H - 0.08, 0), uv, us=(0.5,))      # (in two so its shade is not one smear)
    k.south(-2.32, -0.98, HEAD + 0.08, H, DZ, p["over"].uv())
    k.box(-2.32, -0.98, HEAD, HEAD + 0.08, DZ, DZ + 0.05, trim, "SD")
    k.south(2.26, 3.35, 0.08, H, S - 0.16, p["stair"].uv())
    st, y = p["step"], FL + 0.004                            # the doorway's floor, up to the slant and a hair over the room's
    k.up(-2.32, -0.98, DZ, S, y, st.uv(0, 0, 0.6, st.mh))
    u0, v0, u1, v1 = st.uv(0.6, 0, 2.0, st.mh)
    k.shape4([(-0.98, y, S), (2.08, y, S), (2.08, y, S - 0.18), (-0.98, y, DZ)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    window_shelf(k)
    k.door_leaf(-1.05, DZ - 1.01, DZ - 0.05, 0.10, 2.36, p["leaf"].uv(), edge=trim)
    # --- the canopy
    so, ca = p["soffit"].uv(), p["canopy"]
    k.down(W, 0, DZ, S + 1.43, H, so)
    k.down(0, E, DZ, S + 1.43, H, flip(so))
    k.box(W, E, H, 3.95, S + 1.35, S + 1.47, ca.uv(), "SNEW", uvs={"E": ca.uv(0, 0, 0.2, 0.44), "W": ca.uv(0, 0, 0.2, 0.44)})
    for f, x in ((k.west, W), (k.east, E)):
        f(S, S + 1.35, H, 3.85, x, ca.uv(0, 0, 1.4, 0.34))
    k.up(W, E, S, S + 1.35, 3.85, p["roof"].uv(0, 0, 6, 1.4))
    k.south(W, E, 3.85, 4.06, S, trim, tint=0.7)
    # --- the bricks that came back, and their window
    hx0, hx1, hy0, hy1 = HOLE
    o = p["old"]
    k.small = True
    k.on("painted").facade(o, hx0, hx1, hy0, hy1, S, [(2.20, 1.30, 5.45, 7.95)], ox=hx0, oy=hy0)
    k.round_head(o, 2.20, 1.12, 5.45, 7.29, 7.95, S, 1.55, 2.85, back=0.14, ox=hx0, oy=hy0, n=8, reveal=o.uv(0.0, 0.2, 0.3, 2.2))
    for i in range(len(k.quads)):                            # round_head makes walls; these bricks are not the coat
        if k.quads[i][3] == "wall":
            k.quads[i] = (*k.quads[i][:3], "painted")
    k.on("painted").south(1.64, 2.76, 5.45, 7.85, S - 0.14, p["attic"].uv())
    k.box(1.53, 2.87, 5.31, 5.45, S, S + 0.12, cream, "SUDEW")
    k.box(2.10, 2.30, 7.80, 8.03, S, S + 0.13, cream, "SDEWU")
    for y in (5.65, 8.55):                                   # the frame that held it
        k.box(hx0, hx1, y - 0.025, y + 0.025, S + 0.06, S + 0.10, trim, "SUD")
    k.small = False
    k.south(hx0, E, hy1, PARA, S, o.uv(0, 0.0, 2.5, 0.10))
    # --- the metal coat
    F, front = S + 0.20, p["front"]
    k.on("wall").facade(front, W, E, FRONT0, hy1, F, [((hx0 + hx1) / 2, hx1 - hx0, hy0, hy1 + 0.001)], oy=FRONT0, cut_y=(6.55,))
    edge = front.uv(0.2, 2.6, 0.4, 4.8)
    k.west(S, F, FRONT0, PARA, W, edge)
    k.east(S, F, FRONT0, hy1, E, edge)
    k.east(S, F, hy0, hy1, hx0, edge, tint=0.7)
    k.west(S, F, hy0, hy1, hx1, edge, tint=0.6)
    k.up(hx0, hx1, S, F, hy0, edge, tint=0.8)
    k.down(W, E, S, F, FRONT0, edge, tint=0.6)
    k.thin = True
    for xs, y1 in ((RIBS, hy1), (LOW, hy0)):
        for x in xs:
            k.south(x - 0.045, x + 0.045, FRONT0, y1, F + 0.06, front.uv(x + 3.75 + 0.36, 0.1, x + 3.75 + 0.42, y1 - FRONT0))
            k.west(F, F + 0.06, FRONT0, y1, x - 0.045, edge, tint=0.62)
            k.east(F, F + 0.06, FRONT0, y1, x + 0.045, edge, tint=0.85)
    bent = [(1.05, 7.75, F), (1.40, 7.95, F + 0.24), (1.46, 9.02, F + 0.20), (1.05, 9.05, F)]       # the corner that tore
    fu = front.uv(4.2, 3.7, 4.55, 4.95)
    k.shape4(bent, [(fu[0], fu[1]), (fu[2], fu[1]), (fu[2], fu[3]), (fu[0], fu[3])])
    k.shape4(bent[::-1], [(fu[0], fu[3]), (fu[2], fu[3]), (fu[2], fu[1]), (fu[0], fu[1])], 0.45)
    k.thin = False
    k.on("painted").box(W, hx0, hy1, 9.17, S - 0.02, S + 0.28, trim, "SUDEW")
    # --- the sides, the roof, the alley
    k.party(HIGH, PARA, cheek=3.0)
    k.up(W, E, S - 0.28, S, PARA, cream)
    k.top(ROOF, HIGH, PARA)
    k.alley(HIGH, (-1.65, 1.15, 2.28), up=[(x, 1.10, 5.10, 7.20, "rear") for x in (-1.65, 1.65)], floor2=4.10)
    k.on("painted").door_leaf(-1.15, N + 0.29, N + 1.23, 0.10, 2.26, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-2.40, -0.90, 0.90))
    k.up(-2.23, -1.07, N, N + 0.28, FL, p["step"].uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.29, E - 0.29, 3.85, N + 0.28, S - 0.28
    k.room(x0, x1, top, z0, z1, tile=(2, 9))
    k.room_end(x0, x1, FL, top, z0, [(-1.65, 1.15, FL, 2.28)])
    iw = p["inwin"]
    k.north(x0, -2.38, FL, H, z1, iw.uv(0, 0, 1.1, iw.mh))
    k.west(DZ, z1, FL, H, -2.38, iw.uv(0, 0, 1.1, iw.mh))
    k.north(-2.38, -0.92, HEAD, H, DZ - 0.08, k.plaster())
    k.down(-2.32, -0.98, DZ - 0.08, DZ, HEAD, wood)
    for x0_, x1_, x, f in ((-2.38, -2.32, -2.32, k.east), (-0.98, -0.92, -0.98, k.west)):
        k.north(x0_, x1_, FL, HEAD, DZ - 0.08, wood)
        f(DZ - 0.08, DZ, FL, HEAD, x, wood)
    iu = iw.uv()
    a, b = (-0.92, DZ - 0.08), (2.08, z1)
    k.face((b[0], FL, b[1]), (a[0] - b[0], 0, a[1] - b[1]), (0, H - FL, 0), iu)
    k.room_end(b[0], x1, FL, H, z1, way="north")
    k.room_end(x0, x1, H, top, z1, way="north")
    ct = p["counter"]
    k.island(1.30, 2.60, 1.04, -1.40, 4.40, ct.uv(), ct.uv(0, 0, 1.3, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30, 25, 20), paint, shape, WALL, ("front",), HIGH, 9.17,
                "Main Street kit, painted: the brick front in its aluminium coat of 1962. `wall`, the metal, takes the game's tint; "
                "outside 2 surfaces, its room 1 in a part of its own (`inside`), one image painted by its script.",
                strength=0.44, far={"roof": ROOF, "jut": 0, "lip": 0.2, "tops": lambda m, k, trim: m.box(k.W, k.E, 3.51, 3.95, k.S, k.S + 1.45, trim, "SUDEW")})
    M.pictures(BASE + "_painted", 30, 9.2, 7.5, ("front", "back", "in", -1.65))
