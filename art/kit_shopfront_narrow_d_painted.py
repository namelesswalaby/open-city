"""Main Street's shop front kit, painted: `kit_shopfront_narrow_d`, the low one (7.50 m wide, one storey, 5.25 m).

1954, put up in the gap a fire left: long thin buff bricks, a chrome-edged lid, plate glass over speckled terrazzo and a
flat roof with a cooling box on it. Its flaw: something hit the big window. The star was taped over and nobody has
come. Drops into the old model's place: same outside, doors, floor and solid.

Run with:  python3 art/build.py kit_shopfront_narrow_d_painted
Writes kit_shopfront_narrow_d_painted and _20, the same with see-through shop windows (..._painted_glass), a _far of each, their records,
the image and pictures. Brushes and shared shape: art/lib/oc_painter_main.py.
The two depths have their windows dressed differently. With real glass the crack goes with the pane; the tape stays, as
two strips of its own.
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

BASE = "kit_shopfront_narrow_d"
WALL = "#b5a283"
TRIM, LIT, DARK = "#a9ada6", "#f0efe4", "#3b4140"
DOOR = "#b5822e"
ROOF, HIGH = 4.53, 5.15
LOOK = {"trim": TRIM, "lit": LIT, "dark": DARK, "slab": "#8a5f55", "chip": "#dccbb4", "post": 0.05,
        "scene": {"shade": "#5f8a80", "wall": "#6d6a56", "glow": "#a08a5a", "cloth": "#b9523a"}}
ROMAN = dict(tone="#e2dccf", tints=("#d2c9b8", "#efe9dc", "#d9d0c0", "#c6bba9"), long=0.42, high=0.085, gap=0.016)


def fascia(r):
    """The bricks over the glass, 7.5 x 1.9 m from 3.25: a cleaner oblong where the board has always been, and drips."""
    M.brick(r, **ROMAN)
    r.mottle(1.4, 0.8, 0.08, warm=False)
    r.shade(ramp(r.Y, 1.35, 1.9), "#6d5a50", 0.45)
    r.shade(r.noise(0.5, 1.4, 3) ** 2, "#8a7468", 0.35)
    M.run_off(r, 0.1, 7.4, 1.88, n=22, long=(0.3, 1.2), a=(0.2, 0.5))
    r.fill("#efe7d3", r.box(0.35, 0.50, 7.15, 1.34))
    r.mottle(1.0, 0.3, 0.05)
    r.frame(0.35, 0.50, 7.15, 1.34, 0.035, "#8b8d86")
    r.shade(r.box(0.35, 0.44, 7.15, 0.50), INK, 0.45)
    for x in np.arange(0.75, 7.0, 0.86):                     # the clips a sign hangs from
        for y in (0.60, 1.24):
            r.fill("#6d6c66", r.box(x - 0.03, y - 0.03, x + 0.03, y + 0.03))
            r.drip(x, y - 0.03, r.rng.uniform(0.1, 0.35), 0.04, "#8a5230", r.rng.uniform(0.25, 0.6))


def star(r):
    """What hit the glass, in the middle pane, and the tape."""
    x, y = r.mw * 0.55, 1.75
    for k in range(11):
        a, n = k * 0.571 + 0.2, r.rng.uniform(0.25, 0.62)
        b = a + r.rng.uniform(-0.25, 0.25)
        mx, my = x + n * 0.55 * np.cos(a), y + n * 0.55 * np.sin(a)
        r.fill("#e9f0ea", r.line(x, y, mx, my, 0.014) + r.line(mx, my, x + n * np.cos(b), y + n * np.sin(b), 0.010), 0.85)
    for n in (0.10, 0.20):
        q = np.abs(np.sqrt((r.X - x) ** 2 + (r.Y - y) ** 2) - n) < 0.007
        r.fill("#e9f0ea", q, 0.6)
    r.fill("#10181a", r.oval(x, y, 0.03, 0.03))
    for a, n in ((0.75, 0.52), (-0.65, 0.46)):   # tape gone yellow
        q = r.line(x - n * np.cos(a), y - n * np.sin(a), x + n * np.cos(a), y + n * np.sin(a), 0.075)
        r.fill("#d8cda6", q, 0.85)
        r.shade(q * r.noise(0.1, 0.1, 2), "#8a7440", 0.45)


def box_side(r):
    """The cooling box's side: grey sheet, louvres, rust from the screws."""
    r.fill("#a3a79f")
    r.mottle(0.5, 0.4, 0.08)
    for k in range(9):
        y = 0.12 + 0.07 * k
        r.shade(r.box(0.15, y, 1.05, y + 0.035), "#23292a", 0.85)
        r.light(r.box(0.15, y + 0.035, 1.05, y + 0.05), "#ffffff", 0.4)
    r.raised(1.15, 0.12, 1.66, 0.74, 0.03, a=0.5)
    r.raised(0, 0, 1.8, 0.88, 0.03, a=0.4)
    for _ in range(9):
        r.drip(r.rng.uniform(0.1, 1.7), r.rng.uniform(0.4, 0.86), r.rng.uniform(0.2, 0.5), 0.07, "#8a4a2a", r.rng.uniform(0.3, 0.65))


def fan(r):
    r.fill("#a3a79f")
    r.mottle(0.4, 0.4, 0.10)
    d = np.sqrt((r.X - 0.9) ** 2 + (r.Y - 0.75) ** 2)
    r.fill("#23292a", d < 0.56)
    a = np.arctan2(r.Y - 0.75, r.X - 0.9)
    r.fill("#5d6462", (d < 0.52) * (np.sin(a * 5 + d * 3) > 0.35))
    r.fill("#8d938d", (np.abs((d % 0.11) - 0.055) < 0.008) * (d < 0.56))
    r.fill("#8d938d", d < 0.09)
    r.shade(r.noise(0.4, 0.4, 2) ** 3, "#8a4a2a", 0.6)


def paint():
    a = M.Atlas(512, seed=1954)
    a.add("brick", (512, 96), (12.8, 2.4), lambda r: M.side_wall(r, **ROMAN), wrap=True)
    a.add("front", (300, 78), (7.5, 1.9), fascia)
    shop = dict(bulk=0.52, glass=3.05, head=3.12, transom="none", base="chips")
    a.add("shop1", (46, 138), (1.04, 3.15), lambda r: M.display(r, LOOK, "racks", bars=(), **shop))
    a.add("shop2", (186, 138), (4.36, 3.15), lambda r: (M.display(r, LOOK, "racks", bars=(0.33, 0.66), **shop), star(r)))
    a.add("shop3", (186, 138), (4.36, 3.15), lambda r: (M.display(r, LOOK, "modern", bars=(0.33, 0.66), **shop), star(r)))
    a.add("over", (56, 34), (1.30, 0.75), lambda r: M.pane(r, 0.0, 0.0, 1.30, 0.75, seed=4.2, warm=0.6))
    a.add("leaf", (46, 104), (0.96, 2.26), lambda r: M.leaf(r, DOOR, lit="#ecc272", dark="#4a3210", glass=(0.10, 0.94), panels=1))
    a.add("hvac", (74, 38), (1.80, 0.88), box_side)
    a.add("fan", (74, 62), (1.80, 1.50), fan)
    M.indoors(a, 4.10, "#aebfae", "#7d7a6a", tin=False, stock=False, first="home")
    a.add("tape", (24, 8), (0.6, 0.1), M.swatch("#d8cda6"))
    a.add("roof", (90, 90), (6.0, 6.0), M.roof)
    a.add("floor", (78, 78), (3.0, 3.0), lambda r: M.checks(r, a="#cfc6a8", b="#7d5a48"))
    a.add("counter", (72, 36), (2.1, 0.96), lambda r: M.counter(r, wood="#7d5a48", top="#d6cfbd"))
    a.add("step", (56, 36), (2.0, 1.25), M.step)
    a.add("inwin", (62, 92), (2.18, 3.13), lambda r: M.street_glass(r, TRIM))
    a.add("cream", (40, 40), (1.0, 1.0), lambda r: M.stone(r, "#b9b2a0"))
    a.add("trim", (120, 10), (3.75, 0.14), M.swatch(TRIM, edge=0.03))
    a.add("wood", (28, 28), (0.7, 0.7), M.swatch("#7d7a6a"))
    return a.paint(), a.sheet


def shape(sheet, p, name, deep, turn):
    k = M.Front(sheet, p, name, deep, 7.5)
    W, E, N, S = k.W, k.E, k.N, k.S
    cream, trim, wood = p["cream"].uv(), p["trim"].uv(), p["wood"].uv()
    H, HEAD, G = 3.23, 2.39, S - 0.11
    # --- the street: brick ends, a slip of glass, the open door, the big window
    k.piers(((W, -3.39), (3.39, E)), H)
    k.on("painted")
    d2 = p["shop3" if turn else "shop2"].uv()
    k.south(-3.39, -2.30, 0.08, H, G, p["shop1"].uv(), vs=(0.17,))
    k.south(-1.00, 3.39, 0.08, H, G, d2, us=(0.33, 0.66), vs=(0.17,))
    k.south(-2.30, -1.00, 2.47, H, G, p["over"].uv())
    if k.glass:                                              # the tape over the star, now that the pane is real
        tape = p["tape"].uv()
        x, y = -1.00 + 4.39 * 0.55, 1.83
        for i, (a, n) in enumerate(((0.75, 0.52), (-0.65, 0.46))):
            u, v = np.array((np.cos(a), np.sin(a))) * n, np.array((-np.sin(a), np.cos(a))) * 0.037
            q = [(x, y) + s * u + t * v for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            k.shape4([(float(px), float(py), G + 0.004 + 0.003 * i) for px, py in q], [(tape[0], tape[1]), (tape[2], tape[1]), (tape[2], tape[3]), (tape[0], tape[3])])
    k.box(-2.32, -0.98, HEAD, 2.47, S - 0.15, S - 0.05, trim, "SDU")
    for x, f in ((-2.30, k.east), (-1.00, k.west)):          # the frame's depth at the door
        f(S - 0.28, G, 0.08, HEAD, x, p["trim"].uv(0, 0, 0.5, 0.14), tint=0.8)
    k.door_leaf(-1.06, S - 1.13, S - 0.17, 0.10, 2.36, p["leaf"].uv(), edge=trim)
    k.up(-2.30, -1.00, S - 0.28, S, FL, p["step"].uv())
    # --- the lid over the glass, the bricks, the coping
    k.box(W, E, 3.21, 3.35, S - 0.12, S + 0.16, trim, "SUDEW")
    k.on("wall").south(W, E, 3.35, HIGH, S, p["front"].uv(0, 0.10, 7.5, 1.9))
    k.on("painted").box(W, E, 5.10, 5.25, S - 0.28, S + 0.18, trim, "SNUDEW", uvs={"U": cream})
    # --- the sides, the roof and its box, the alley
    k.party(HIGH, HIGH)
    k.top(ROOF, HIGH, HIGH)
    hv = p["hvac"]
    k.on("painted").box(-0.10, 1.70, ROOF, 5.39, -3.25, -1.75, hv.uv(), "NSEWU", uvs={"U": p["fan"].uv(), "E": hv.uv(0.15, 0, 1.65, 0.88), "W": hv.uv(0.15, 0, 1.65, 0.88)})
    k.alley(HIGH, (-1.65, 1.15, 2.28), floor2=4.0)
    k.on("painted").door_leaf(-1.15, N + 0.29, N + 1.23, 0.10, 2.26, p["leaf"].uv(), edge=wood)
    k.ground(rear=(-2.40, -0.90, 0.90))
    k.up(-2.23, -1.07, N, N + 0.28, FL, p["step"].uv())
    # --- the shop
    x0, x1, top, z0, z1 = W + 0.29, E - 0.29, 4.20, N + 0.28, S - 0.28
    k.room(x0, x1, top, z0, z1, tile=(2, 9))
    k.room_end(x0, x1, FL, top, z0, [(-1.65, 1.15, FL, 2.28)])
    iw = p["inwin"]
    k.north(x0, -2.30, FL, H, z1, iw.uv(0, 0, 1.1, iw.mh))
    k.north(-1.00, 1.23, FL, H, z1, iw.uv())
    k.north(1.23, x1, FL, H, z1, flip(iw.uv()))
    k.room_end(-2.30, -1.00, HEAD, H, z1, way="north")
    k.room_end(x0, x1, H, top, z1, way="north")
    k.down(-2.30, -1.00, z1, S - 0.10, HEAD, wood)
    ct = p["counter"]
    k.island(1.275, 2.625, 1.04, 0.25, 5.75, ct.uv(), ct.uv(0, 0, 1.3, 0.96), ct.uv(0, 0.88, 2.1, 0.95))
    return k


if __name__ == "__main__":
    M.build_set(BASE, (30, 20), paint, shape, WALL, ("front", "brick"), HIGH, 5.25,
                "Main Street kit, painted: the one-storey shop of 1954. `wall` takes the game's tint; outside 2 surfaces, its room 1 in a "
                "part of its own (`inside`), one image painted by its script.",
                strength=0.5, far={"roof": ROOF, "jut": 0.18, "lip": 0.1, "roof_name": "roof",
                                   "tops": lambda m, k, trim: m.box(-0.10, 1.70, ROOF, 5.39, -3.25, -1.75, trim, "NSEWU")})
    M.pictures(BASE + "_painted", 30, 5.6, 7.5, ("front", "back", "in", -1.65))
