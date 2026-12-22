"""Oxgate east side: the Post Street shops, painted (`oxgate_post_street_shops`).

    python3 art/build.py oxgate_post_street_shops

A two-storey brick block of 1908, 46 x 15.4 m, let to four unlike shops: a coin laundry, a noodle takeaway with a
red awning and a steel flue up the back, a narrow shoe repairer's with a boot on a bracket, and the last video
shop, on the corner. A street door and a stair in the middle serve six flats; behind, bins and an iron gallery.

The outline, the bays, the awning, the stairs and what a body bumps into are shapes. Each shop's front is one
picture from pavement to string course, its goods behind the glass; brick, windows and lettering are paint too.

Game axes (x east, y up, z south), front to the south, zero at the ground floor.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_post_street_shops"
X0, X1, Z0, Z1 = -23.0, 23.0, -7.7, 7.7
T = 0.3
F1, ROOF, PAR = 4.2, 7.6, 8.25
PARTY = (-11.4, -1.6, 1.6, 9.8)                  # the walls between the shops
SX, SZ, RUN = 0.8, 4.9, 1.48                     # the stair: half its width, where it starts, how steep

PLAIN = {
    "stone": "#cfc7b4", "blue": "#36769c", "red": "#a6382b", "brown": "#4a3222", "cobalt": "#24468e", "yellow": "#d9ad30", "plaster": "#e5dfd2", "wood": "#785334", "door": "#593a24",
    "steel": "#b8c0c7", "white": "#e6e8ea", "iron": "#292d30", "bin": "#2e523f", "lamp": "#f5e6b4", "reveal": "#bfae98", "frame": "#3a3f42",
}


def washer(r, x, y, w=0.86, h=1.04):
    r.fill("#e6e8ea", r.box(x, y, x + w, y + h))
    r.raised(x + 0.01, y + 0.02, x + w - 0.01, y + h, 0.025)
    r.fill("#8f9ba2", r.box(x + 0.04, y + h * 0.82, x + w - 0.04, y + h - 0.04))
    r.fill("#c0432e", r.oval(x + w * 0.8, y + h * 0.89, 0.04, 0.04))
    r.fill("#8d989e", r.oval(x + w / 2, y + h * 0.45, w * 0.33, w * 0.33))
    r.fill("#26333a", r.oval(x + w / 2, y + h * 0.45, w * 0.26, w * 0.26))
    r.fill(("#b5532f", "#5f7f9a", "#d8c9a0", "#7a4f6a")[int(r.rng.integers(4))], r.oval(x + w * 0.47, y + h * 0.39, w * 0.19, w * 0.13))
    r.light(r.oval(x + w * 0.40, y + h * 0.52, w * 0.07, w * 0.09), "#ffffff", 0.6)


def laundry(r, x0, y0, x1, y1):
    r.fill("#a9c0c4", r.box(x0, y0 + 0.2, x1, y1), 0.45)
    for x in np.arange(x0 + 0.1, x1 - 0.8, 0.94):
        washer(r, x, y0 + 0.02, 0.9, 1.0)
    for i, x in enumerate(np.arange(x0 + 0.5, x1 - 0.5, 0.62)):                    # a line of somebody's shirts
        c = ("#efe8d6", "#5f7f9a", "#c0432e", "#d8c25a", "#7fa08c")[i % 5]
        r.fill(c, r.poly([(x, y1 - 0.45), (x + 0.42, y1 - 0.45), (x + 0.36, y1 - 1.0), (x + 0.06, y1 - 1.0)]), 0.9)
    r.fill("#3a3f42", r.box(x0, y1 - 0.45, x1, y1 - 0.42))
    for x in (x0 + 1.6, x1 - 1.6):
        r.fill("#fff6d8", r.box(x - 0.6, y1 - 0.2, x + 0.6, y1 - 0.12))


def noodles(r, x0, y0, x1, y1):
    r.fill("#b9622e", r.box(x0, y0 + 0.9, x1, y1), 0.45)
    r.fill("#b8c0c7", r.box(x0, y0 + 0.05, x1, y0 + 0.75))                          # the counter, pots behind it
    r.light(r.box(x0, y0 + 0.68, x1, y0 + 0.75), "#ffffff", 0.5)
    for x, w in ((x0 + 0.5, 0.26), (x0 + 1.25, 0.32), (x0 + 2.0, 0.24)):
        r.fill("#8a9298", r.box(x - w, y0 + 0.75, x + w, y0 + 1.10))
        r.light(r.oval(x, y0 + 1.42, w * 1.1, 0.42, 0.95), "#fff4e0", 0.5)           # steam
    for i, x in enumerate((x0 + 0.55, x0 + 1.55, x0 + 2.55, x0 + 3.55)):            # paper lanterns
        r.fill("#c8321f", r.oval(x, y1 - 0.42, 0.20, 0.17))
        r.light(r.oval(x, y1 - 0.42, 0.13, 0.12), "#ffc05a", 0.75)
        r.fill("#2a1c14", r.box(x - 0.01, y1 - 0.26, x + 0.01, y1))
    r.fill("#5a8aa0", r.box(x1 - 1.3, y0 + 0.78, x1 - 0.2, y0 + 1.35))              # the carp
    for x, y in ((x1 - 1.0, y0 + 1.0), (x1 - 0.55, y0 + 1.15)):
        r.fill("#e0762e", r.oval(x, y, 0.13, 0.06))
        r.fill("#e0762e", r.poly([(x + 0.10, y), (x + 0.20, y + 0.06), (x + 0.20, y - 0.06)]))


def shoe_row(r, x0, x1, y, h):
    for i, x in enumerate(np.arange(x0 + 0.04, x1 - 0.26, 0.31)):
        c = ("#6b3f24", "#26221f", "#8c2f26", "#a87a45", "#3f4a5a")[int(r.rng.integers(5))]
        r.fill(c, r.box(x, y, x + 0.12, y + min(h * 0.75, 0.30 if i % 3 else 0.17)))
        r.fill(c, r.oval(x + 0.15, y + 0.05, 0.11, 0.06))
        r.fill("#1c1512", r.box(x, y, x + 0.26, y + 0.02))


def cobbler(r, x0, y0, x1, y1):
    cv.shelves(r, x0 + 0.1, y0 + 0.02, x1 - 0.1, y1 - 0.42, 4, lambda q, a, c, y, h, i: shoe_row(q, a, c, y, h), back="#5a4430")
    for x in (x0 + 1.0, x1 - 1.0):
        cv.lamp_in(r, x, y1 - 0.55, y1)


def tapes(r, x0, x1, y, h, gap=0.06):
    for x in np.arange(x0 + 0.02, x1 - 0.12, 0.135):
        if r.rng.random() < gap:
            continue
        c = ("#24468e", "#c0432e", "#d9ad30", "#2a2d30", "#5f8a5a", "#7a4f8a", "#efe8d6")[int(r.rng.integers(7))]
        r.fill(c, r.box(x, y, x + 0.12, y + h * 0.88))
        r.fill("#efe8d6", r.box(x + 0.015, y + h * 0.55, x + 0.105, y + h * 0.70), 0.7)


def poster(r, x, y, kind):
    r.fill("#efe8d6", r.box(x - 0.45, y, x + 0.45, y + 1.25))
    sky, sun, land = (("#c0432e", "#f0c45a", "#26221f"), ("#24468e", "#efe8d6", "#1c2a44"), ("#d9ad30", "#c0432e", "#5a3a22"))[kind]
    r.fill(sky, r.box(x - 0.40, y + 0.28, x + 0.40, y + 1.20))
    r.fill(sun, r.oval(x + (0.12, -0.14, 0.0)[kind], y + 0.82, 0.18, 0.18))
    r.fill(land, r.poly([(x - 0.40, y + 0.28), (x + 0.40, y + 0.28), (x + 0.40, y + 0.55), (x + 0.05, y + 0.72), (x - 0.40, y + 0.42)]))
    r.letters(("IRON TIDE", "MOON BUS", "LAST GOAT")[kind], x, y + 0.09, 0.10, "#26221f", thick=0.22, thin=0.16, gap=0.25, serif=False)
    r.light(r.box(x - 0.45, y, x + 0.45, y + 1.25), "#dfe6e6", 0.18)                 # ten summers in that window


def video(r, x0, y0, x1, y1):
    r.fill("#3b4b63", r.box(x0, y0, x1, y1), 0.55)
    cv.shelves(r, x0 + 0.1, y0, x1 - 0.1, y0 + 1.75, 5, lambda q, a, c, y, h, i: tapes(q, a, c, y, h), back="#22304a", wood="#d9ad30")
    for x in (x0 + 1.5, x1 - 1.5):
        r.fill("#fff6d8", r.box(x - 0.7, y1 - 0.18, x + 0.7, y1 - 0.10))
    if x1 - x0 > 5:
        for i, x in enumerate((x0 + 1.1, x0 + 3.8, x0 + 6.5)):
            poster(r, x, y0 + 0.62, i)


def front(b, w, colour, win, door, inside, name, sign, ink, board, second="", serif=False, **k):
    """One shop's ground floor in one picture: win and door are (middle, width, sill, head) from its left end."""
    r = b.piece(w, F1, 40, name=name)
    op.brick(r, "#a96649")
    r.shade(r.box(0, 0, w, F1) * op.ramp(r.Y, 3.0, 4.2), op.SOOT, 0.15)
    m, ww, s, h = win
    r.fill(colour, r.box(m - ww / 2 - 0.14, 0.0, m + ww / 2 + 0.14, h + 0.12))
    n = max(2, round(ww / 1.6))
    for i in range(n):
        a = m - ww / 2 + ww * i / n
        r.raised(a + 0.08, 0.14, a + ww / n - 0.08, s - 0.12, 0.035, sunk=True)
    cv.show_window(r, m - ww / 2, s, m + ww / 2, h, inside, k.pop("frame", colour), k.pop("cols", 2), **k)
    u, dw, _, dh = door
    r.fill(colour, r.box(u - dw / 2 - 0.12, 0, u + dw / 2 + 0.12, dh + 0.12))
    r.fill(op.mix(colour, "#000000", 0.12), r.box(0.25, 3.17, w - 0.25, 3.98))
    r.raised(0.25, 3.17, w - 0.25, 3.98, 0.04)
    r.shade(r.box(0.25, 3.05, w - 0.25, 3.17), op.NIGHT, 0.45)
    q = r.cut(w * 0.5 - min(3.4, w * 0.38), 3.26, w * 0.5 + min(3.4, w * 0.38), 3.90, name=name + " sign")
    cv.signboard(q, sign, board, ink, edge=ink, second=second, serif=serif, thick=0.24)
    op.weather(r, 0.0, 0.45, 2)
    return r


def paint(b):
    k = {}

    def tiled(r):                                                               # white tile to the shoulder in the wet shops
        cv.lined(r, "#dfe4e0", "#e9e4d6", 1.5, matchboard=False, rail="#36769c", top=None, skirting="#4a4f52")
        r.shade(r.box(0, 0.12, r.mw, 1.45) * (((r.X / 0.2) % 1.0 < 0.08) | ((r.Y / 0.2) % 1.0 < 0.09)), op.STAIN, 0.3)
    cv.strips(b, 34, {
        "brick": (3.6, 30, lambda r: (op.brick(r, "wall"), cv.runs(r, 24, r.mh, (0.5, 2.4), "#8c857c", 0.35)), "wall", "zero"),
        "base": (1.6, 28, lambda r: op.brick(r, "#784631"), "painted", "zero"),
        "tiled": (3.0, 28, tiled), "lined": (3.0, 28, lambda r: cv.lined(r, "#8a5a3c", "#e0d6bd", 1.0, matchboard=False, rail="#593a24", top=None, skirting="#3a281e")),
        "floor": (1.6, 28, lambda r: (cv.tiles(r, "#c5bfb0", "#aeb3ab", 0.4), r.shade(r.noise(1.4, 0.8) ** 2, op.STAIN, 0.3)), "painted", "zero"),
        "carpet": (1.6, 26, lambda r: (r.fill("#3b4b63"), r.mottle(0.05, 0.05, 0.2), [r.fill(c, r.oval(r.rng.uniform(0.2, r.mw - 0.2), r.rng.uniform(0.15, 1.45), 0.07, 0.07), 0.7) for c in ("#d9ad30", "#c0432e", "#5a8aa0") for _ in range(60)])),
        "boards": (1.4, 26, lambda r: cv.boards(r, "#927758", 0.15)), "roof": (2.0, 26, cv.felt),
        "paving": (1.5, 28, lambda r: cv.ground(r, "#9c988f", joint=1.5)), "asphalt": (1.5, 26, lambda r: cv.ground(r, "#5a5a5b"))})
    b.paints["floor"].slide = 0.0

    k["laundry"] = front(b, 11.6, "#36769c", (4.4, 6.8, 0.80, 3.0), (9.8, 1.35, 0, 2.38), laundry, "laundry front", "SPIN CYCLE", "#24506e", "#e9eef0", "COIN LAUNDRY   NO DYEING, NO SLEEPING", cols=3, warm="#9fb0ae", dark="#5a6a70", floor="#8f9a98", seed=0.3)
    k["noodles"] = front(b, 9.8, "#a6382b", (2.8, 4.2, 0.88, 3.0), (7.0, 1.28, 0, 2.38), noodles, "takeaway front", "THE LUCKY CARP", "#f0c45a", "#7a2018", "NOODLES   RICE   SOUP", cols=2, warm="#c0743a", seed=1.2)
    k["shoes"] = front(b, 8.2, "#4a3222", (5.1, 4.1, 0.85, 3.0), (1.7, 1.22, 0, 2.35), cobbler, "shoe repairer's front", "HEEL AND SOLE", "#4a3222", "#e3d3ae", "WHILE YOU WAIT, IF YOU CAN WAIT", cols=2, seed=2.1, serif=True)
    k["video"] = front(b, 13.2, "#24468e", (8.0, 7.6, 0.78, 3.0), (2.2, 1.40, 0, 2.38), video, "video shop front", "REWIND VIDEO", "#24468e", "#e6bd3c", "STILL OPEN   STILL TWO FOR ONE ON TUESDAYS", cols=3, warm="#5a6a8a", dark="#26304a", floor="#3b4b63", seed=0.9)
    r = b.piece(8.9, 0.4, 40, name="takeaway awning")
    r.fill("#a6382b")
    r.letters("SOUP    NOODLES    RICE    SOUP    NOODLES", 4.45, 0.13, 0.19, "#f0c45a", thick=0.2, thin=0.14, gap=0.3, serif=False)
    r.fill("#f0c45a", r.box(0, 0.02, 8.9, 0.05))
    k["valance"] = r

    st = "#cfc7b4"
    b.windows = {}
    for (w, h), c, q in (((1.15, 1.65), 2, dict(blinds=(0.4, 0.4))), ((1.5, 1.65), 3, dict(blinds=(0.0, 0.15, 0.0), seed=1.0, glow=0.2)), ((1.25, 1.6), 1, dict(blinds=(0.55,), seed=2.0))):
        b.windows[(w, h)] = (outer_window(b, w, h, c, 2, "#4a3a2c", st, px=36, **q), inner_window(b, w, h, c, 2, frame="#785334", wall="#e0d6bd", px=24, seed=q.get("seed", 0.0)))
    k["side"] = cv.shop_window(b, 3.4, 2.2, video, "#24468e", 2, px=38, trim=st, name="video side window", warm="#5a6a8a", dark="#26304a", floor="#3b4b63", seed=0.2)
    k["shop_in"] = inner_window(b, 5.0, 2.2, 3, 1, frame="#3a3f42", wall="#e9e4d6", px=22, meet=None, seed=1.0, land="#8d8878", name="shop window inside")
    for key, c in (("bay_a", "#785334"), ("bay_b", "#3f5a4a")):                      # two bays, painted by two landlords
        r = b.piece(2.7, 2.9, 38, name="bay, " + ("west" if key == "bay_a" else "east"))
        r.fill(c)
        r.fill(st, r.box(0, 0, 2.7, 0.34))
        r.shade(r.box(0, 0.26, 2.7, 0.34), op.SOOT, 0.4)
        r.fill("#5a5f64", r.box(0, 2.66, 2.7, 2.9))
        for a, q, bl_ in ((0.08, 0.80, 0.5), (0.88, 1.82, 0.0), (1.90, 2.62, 0.3 if key == "bay_a" else 0.0)):
            cv.lights(r, a, 0.46, q, 2.56, 1, 2, c, 0.05, (bl_,), a + (key == "bay_b"), 0.25)
        k[key] = r
    r = b.piece(1.3, 0.42, 48, name="date stone")
    cv.signboard(r, "1908", st, "#6b6252", edge="#a89f8a")
    k["date"] = r
    b.doors = {}
    for key, c, n, g in (("door", "#593a24", "street door", True), ("blue", "#36769c", "laundry door", True), ("red", "#a6382b", "takeaway door", True), ("cobalt", "#24468e", "video door", True), ("flat", "#6b4a34", "flat door", False), ("iron", "#4a5054", "service door", False)):
        r = b.piece(1.0, 2.3, 34, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    r = b.piece(0.4, 0.46, 60, name="bells")
    r.fill("#b8c0c7")
    for i in range(6):
        r.fill("#efe8d6", r.box(0.05, 0.05 + 0.065 * i, 0.25, 0.09 + 0.065 * i))
        r.fill("#292d30", r.oval(0.32, 0.07 + 0.065 * i, 0.02, 0.02))
    k["bells"] = r
    r = b.piece(0.36, 0.46, 60, name="boot")
    r.fill("#e3d3ae")
    r.fill("#4a3222", r.box(0.08, 0.12, 0.19, 0.42) + r.oval(0.21, 0.14, 0.12, 0.07))
    r.fill("#1c1512", r.box(0.08, 0.06, 0.32, 0.09))
    k["boot"] = r

    r = b.piece(0.92, 1.04, 40, name="washing machine")
    washer(r, 0.0, 0.0, 0.92, 1.04)
    k["washer"] = r
    r = b.piece(5.8, 2.1, 30, name="dryers")
    r.fill("#d5dadd")
    for i in range(6):
        for j in range(2):
            x, y = 0.05 + 0.96 * i, 0.12 + 0.98 * j
            r.raised(x, y, x + 0.9, y + 0.92, 0.025)
            r.fill("#7d888e", r.oval(x + 0.45, y + 0.42, 0.34, 0.34))
            r.fill("#2a363c", r.oval(x + 0.45, y + 0.42, 0.28, 0.28))
            r.light(r.oval(x + 0.36, y + 0.52, 0.08, 0.10), "#ffffff", 0.4)
    k["dryers"] = r
    r = b.piece(5.4, 0.75, 40, name="menu")
    r.fill("#7a2018")
    for i in range(6):
        x = 0.1 + 0.88 * i
        r.fill("#efe8d6", r.box(x, 0.05, x + 0.80, 0.70))
        r.fill(("#d98a2e", "#c8a04a", "#a6382b", "#e0b45a", "#7f9f45", "#b9622e")[i], r.oval(x + 0.4, 0.50, 0.30, 0.13))
        r.fill("#f1efe6", r.oval(x + 0.4, 0.47, 0.32, 0.05), 0.8)
        for j in range(3):
            r.fill("#5a4a3a", r.box(x + 0.06, 0.09 + 0.08 * j, x + 0.55, 0.12 + 0.08 * j))
            r.fill("#a6382b", r.box(x + 0.62, 0.09 + 0.08 * j, x + 0.74, 0.12 + 0.08 * j))
    k["menu"] = r
    r = b.piece(3.2, 1.05, 30, name="steel counter")
    r.fill("#b8c0c7")
    r.mottle(1.4, 0.2, 0.08)
    for i in range(3):
        r.raised(0.05 + 1.05 * i, 0.08, 1.02 + 1.05 * i, 0.94, 0.03)
    k["counter"] = r
    r = b.piece(3.6, 1.95, 30, name="shoe racks")
    cv.shelves(r, 0, 0, 3.6, 1.95, 5, lambda q, a, c, y, h, i: shoe_row(q, a, c, y, h), back="#3a281e", wood="#6b4a34")
    k["racks"] = r
    r = b.piece(3.1, 1.64, 34, name="tapes")
    cv.shelves(r, 0, 0, 3.1, 1.64, 5, lambda q, a, c, y, h, i: tapes(q, a, c, y, h, 0.03), back="#1c2a4a", wood="#d9ad30")
    k["tapes"] = r
    r = b.piece(1.9, 1.3, 28, name="bin")
    cv.drawers(r, "#2e523f", 2, 1, handle="#1c2a22")
    k["bin"] = r
    r = b.piece(2.0, 1.4, 24, name="bed")
    r.fill("#a88a9a")
    r.shade((r.X / 0.25) % 1.0 < 0.15, op.STAIN, 0.4)
    r.fill("#efe8d6", r.box(1.5, 0.1, 1.95, 1.3))
    k["bed"] = r
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#785334", "#5a4030", "#3a2f26", px=30)
    b.tables = cv.tables(b, "#8a6440", "#3a2f26", px=22)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1], "stone", "stone", "wood"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1600, seed=1908), [(X0 + 0.1, X1 - 0.1, 0.0, ROOF - 0.32, Z0 + 0.1, Z1 - 0.1)], px=38)
    k = paint(b)
    m = b.m
    fz, bz, wx, ex = Z1 - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, PARTY[3], Z0, Z1, "floor")
    b.pad(PARTY[3], X1, Z0, Z1, "carpet")
    b.skirt(X0, X1, Z0, Z1, "base", sides="ew", out=0.03)
    b.pad(X0 - 0.6, X1 + 0.6, Z1, Z1 + 1.9, "paving", edge="paving")
    b.pad(X0 - 0.3, X1 + 0.3, Z0 - 2.9, Z0, "asphalt", edge="asphalt")

    # --- the front: four shops, each in one picture; the flats' door between them ---
    b.levels = [0.04]
    doors = {"blue": (-13.2, 1.35, 0.0, 2.38), "red": (-4.4, 1.28, 0.0, 2.38), "door": (0.0, 1.3, 0.0, 2.42), "cobbler": (3.3, 1.22, 0.0, 2.35), "cobalt": (12.0, 1.4, 0.0, 2.38)}
    edges = (X0,) + PARTY + (X1,)
    for (a, c), key, line, way in zip(zip(edges, edges[1:]), ("laundry", "noodles", None, "shoes", "video"), ("tiled", "tiled", "lined", "lined", "lined"), doors):
        g = doors[way]
        b.wall("x", fz, a, c, 0.0, F1, 1, None if key else "brick", line, gaps=[g], t=T, line_base=0.04, base=0.0)
        if key:
            cv.front_on(b, "s", Z1, a, c, 0.0, k[key], gaps=[g])
        old.door(b, "x", fz, 1, g, m, leaf={"cobbler": "door"}.get(way, way))
    for a, c in ((-22.0, -15.2), (-10.7, -6.5), (4.65, 8.75), (14.0, 21.6)):
        n = 2 if c - a > 6 else 1
        for i in range(n):
            b.show("n", a + (c - a) * i / n, a + (c - a) * (i + 1) / n, 0.72, 3.2, Z1 - T - 0.03, k["shop_in"])
    b.rect("s", -0.95, 0.95, 2.54, 2.80, Z1 + 0.03, "stone")
    b.show("s", 0.88, 1.28, 1.2, 1.66, Z1 + 0.03, k["bells"])
    za, zc = Z1 + 0.04, Z1 + 1.25                                                 # the takeaway's awning
    top = [(-11.0, 3.12, za), (-2.1, 3.12, za), (-2.1, 2.62, zc), (-11.0, 2.62, zc)]
    b.poly(top, "red", look=(0, 1, 0.4))
    b.poly([(x, y - 0.03, z) for x, y, z in top], "red", look=(0, -1, -0.4))
    b.show("s", -11.0, -2.1, 2.24, 2.62, zc + 0.01, k["valance"])
    b.rect("n", -11.0, -2.1, 2.24, 2.62, zc - 0.01, "red")
    for x in (-11.0, -2.1):
        b.poly([(x, 3.12, za), (x, 2.62, zc), (x, 2.24, zc), (x, 2.60, za)], "red", look=(-1 if x < -5 else 1, 0, 0))
        b.poly([(x, 3.12, za), (x, 2.62, zc), (x, 2.24, zc), (x, 2.60, za)], "red", look=(1 if x < -5 else -1, 0, 0))
    b.block((2.35, 3.05, Z1 + 0.42), (0.06, 0.06, 0.84), "iron", sides="sewud")       # the boot
    b.block((2.35, 2.72, Z1 + 0.56), (0.06, 0.6, 0.48), "brown", pics={"e": k["boot"], "w": k["boot"]}, sides="nsewud")
    b.block((13.35, 0.62, Z1 + 0.28), (0.58, 1.18, 0.46), "cobalt", solid=True)      # tapes back after hours

    # --- the flats' front: uneven windows, two bays, a stepped gable over the stair ---
    b.levels = [F1]
    top = ROOF - 0.3
    g = [(-20.6, 1.15, 5.05, 6.7), (-12.6, 1.15, 5.05, 6.7), (-8.4, 1.5, 5.05, 6.7), (-4.2, 1.15, 5.05, 6.7), (0.0, 1.1, 5.2, 6.65), (4.1, 1.15, 5.05, 6.7), (7.8, 1.5, 5.05, 6.7), (11.4, 1.15, 5.05, 6.7), (20.1, 1.25, 5.05, 6.7)]
    old.wall(b, "x", fz, X0, X1, top, "brick", g, bottom=F1, line="lined", out=1, glazed=g)
    for x, key in ((-16.8, "bay_a"), (15.4, "bay_b")):
        r, zb = k[key], Z1 + 0.7
        b.show("s", x - 1.35, x + 1.35, 4.5, 7.15, zb, r)
        b.show("w", Z1, zb, 4.5, 7.15, x - 1.35, r.uv(0, 0, 0.84, 2.9))
        b.show("e", Z1, zb, 4.5, 7.15, x + 1.35, r.uv(1.86, 0, 2.7, 2.9))
        b.rect("d", x - 1.35, x + 1.35, Z1, zb, 4.5, "stone")
        b.rect("u", x - 1.35, x + 1.35, Z1, zb, 7.15, "roof")
        b.hit((x, 5.9, Z1 + 0.34), (2.68, 2.36, 0.72))
        b.show("n", x - 1.2, x + 1.2, 4.85, 6.95, Z1 - T - 0.03, k["shop_in"].region.uv(0, 0, 2.7, 2.4))
    b.rect("s", X0, X1, F1 - 0.03, F1 + 0.15, Z1 + 0.03, "stone")
    b.wall("x", fz, -2.4, 2.4, PAR, 9.05, 1, "brick", "brick", t=T, cap=None, base=0.0)
    b.block((0.0, 9.11, fz), (5.05, 0.12, T + 0.18), "stone", sides="nsewud")
    for x, w in ((-2.4, "w"), (2.4, "e")):
        b.rect(w, Z1 - T, Z1, PAR, 9.05, x, "brick")
    b.show("s", -0.65, 0.65, 8.38, 8.80, Z1 + 0.03, k["date"])

    # --- the ends ---
    b.levels = [0.04, F1]
    g = [(-3.2, 1.3, 1.15, 2.75), (3.4, 1.25, 5.05, 6.7), (-3.2, 1.25, 5.05, 6.7)]
    old.wall(b, "z", wx, Z0, Z1, top, "brick", g, line="lined", out=-1, glazed=g)
    g = [(3.4, 1.25, 5.05, 6.7), (-3.0, 1.25, 5.05, 6.7)]
    old.wall(b, "z", ex, Z0, Z1, top, "brick", g + [(2.8, 3.4, 0.85, 3.05, k["side"], k["shop_in"])], line="lined", out=1, glazed=g)

    # --- the back: two doors for deliveries, the flats' back door, the gallery ---
    ways = [(-16.5, 1.25, 0.0, 2.3), (-6.5, 1.25, 0.0, 2.3), (0.0, 1.22, 0.0, 2.3), (0.0, 1.2, F1, 6.5)]
    g = [(x, 1.2, 5.05, 6.65) for x in (-19.8, -13.2, -6.5, 6.2, 13.2, 19.6)]
    old.wall(b, "x", bz, X0, X1, top, "brick", ways + g, line="lined", out=-1, glazed=g)
    for w, leaf in zip(ways, ("iron", "iron", "flat", "flat")):
        old.door(b, "x", bz, -1, w, m, leaf=leaf)
    for x in (3.4, 16.4):
        b.show("n", x - 0.58, x + 0.58, 0.04, 2.3, Z0 - 0.03, b.doors["iron"])
    b.block((-4.4, 5.1, Z0 - 0.28), (0.48, 7.6, 0.48), "steel", solid=True, sides="nsewud")       # the takeaway's flue
    b.block((-4.4, 9.05, Z0 - 0.28), (0.68, 0.34, 0.68), "steel", sides="nsewud")
    b.block((0.65, F1 - 0.05, Z0 - 0.65), (8.3, 0.1, 1.25), "iron", solid=True, sides="nsewud")
    b.pad(-0.6, 0.6, Z0 - 0.03, Z0 + T, "iron", top=F1, sides="")                  # over the threshold: no gap at its door
    b.hit((0.0, F1 - 0.06, Z0 + T / 2), (1.2, 0.12, T + 0.06))
    old.rail(b, (-3.5, F1, Z0 - 1.24), (4.8, F1, Z0 - 1.24), "iron")
    old.rail(b, (-3.46, F1, Z0 - 1.24), (-3.46, F1, Z0 - 0.05), "iron")
    old.stair(b, "x", 9.2, 4.6, Z0 - 1.08, Z0 - 0.22, 0.04, F1, "iron")
    for x in (-12.2, -10.8, 10.6, 12.1):
        b.block((x, 0.58, Z0 - 1.1), (1.05, 1.16, 0.84), "bin", solid=True, pics={"n": k["bin"].uv(0, 0, 0.95, 1.3)})
    b.block((-8.6, 0.68, Z0 - 1.35), (1.9, 1.34, 1.25), "bin", solid=True, pics={"n": k["bin"]})

    # --- roof and parapet ---
    for along, at, a, c, out in (("x", fz, X0, X1, 1), ("x", bz, X0, X1, -1), ("z", ex, Z0, Z1, 1), ("z", wx, Z0, Z1, -1)):
        b.wall(along, at, a, c, top, PAR, out, "brick", "brick", t=T, cap="stone", base=0.0)
    for way, a, c, at in (("s", X0, X1, Z1 + 0.025), ("n", X0, X1, Z0 - 0.025), ("e", Z0, Z1, X1 + 0.025), ("w", Z0, Z1, X0 - 0.025)):
        b.rect(way, a, c, PAR - 0.14, PAR, at, "stone")
    b.floor(X0 + T, X1 - T, Z0 + T, Z1 - T, ROOF, "roof", thick=0.3, under="plaster")
    for x in (-15.0, -5.5, 7.5, 17.5):
        b.block((x, ROOF + 0.42, -2.5), (1.7, 0.84, 1.35), "steel", solid=True)

    # --- the shops inside ---
    for x, (l, r_) in zip(PARTY, (("tiled", "tiled"), ("tiled", "lined"), ("lined", "lined"), ("lined", "lined"))):
        b.wall("z", x, Z0 + T, Z1 - T, 0.04, F1 - 0.24, 1, r_, l, t=0.22, base=0.04, line_base=0.04)
    for i in range(5):
        z = -3.8 + 1.85 * i
        b.block((-21.9, 0.56, z), (0.92, 1.04, 0.86), "white", solid=True, pics={"e": k["washer"]})
    for x, a in ((-19.8, 0.0), (-13.2, 2.9)):                                     # two banks, the back door between them
        b.block((x, 1.09, -6.7), (2.9, 2.1, 0.96), "white", solid=True, pics={"s": k["dryers"].uv(a, 0, a + 2.9, 2.1)})
    b.block((-17.2, 0.46, 0.6), (1.2, 0.88, 3.8), "blue", solid=True)
    b.block((-17.0, 1.02, 1.4), (0.6, 0.24, 0.8), "yellow")                       # somebody's basket
    b.block((-6.5, 0.56, -1.2), (6.4, 1.04, 0.8), "steel", solid=True, sides="ewu")
    for a in (-9.7, -6.5):
        b.show("s", a, a + 3.2, 0.04, 1.08, -0.79, k["counter"])
        b.show("n", a, a + 3.2, 0.04, 1.08, -1.61, k["counter"])
    b.block((-6.5, 2.55, -2.1), (5.4, 0.75, 0.08), "red", pics={"s": k["menu"]}, sides="nsewud")
    b.block((-9.2, 0.36, 4.8), (2.4, 0.64, 0.56), "red", solid=True)
    b.block((6.2, 0.54, 0.2), (0.76, 1.0, 4.2), "wood", solid=True)
    b.block((8.6, 0.72, -2.2), (0.85, 1.36, 2.6), "iron", solid=True)
    for z in (-3.0, -2.2, -1.4):                                                  # brushes on the finishing machine
        b.block((8.1, 1.15, z), (0.2, 0.3, 0.3), "yellow", sides="nsewud")
    b.block((8.9, 1.02, 3.2), (0.48, 1.95, 3.6), "brown", solid=True, pics={"w": k["racks"]})
    b.show("e", -5.4, -1.8, 0.04, 1.99, 1.6 + 0.14, k["racks"])
    b.block((12.4, 0.52, 3.2), (0.82, 0.96, 2.8), "cobalt", solid=True)
    b.block((12.4, 1.16, 2.6), (0.4, 0.32, 0.45), "iron")
    for x in (15.4, 18.2, 20.9):
        b.block((x, 0.86, -0.6), (0.76, 1.64, 6.2), "cobalt", solid=True, sides="nsu")
        for w, d in (("e", 0.38), ("w", -0.38)):
            for i in range(2):
                b.show(w, -3.7 + 3.1 * i, -0.6 + 3.1 * i, 0.04, 1.68, x + d, k["tapes"])
    b.show("s", 14.0, 20.2, 0.6, 2.24 + 0.6, Z0 + T + 0.03, k["tapes"])
    for x, z in ((-17.2, 2.8), (-17.2, -3.4), (-6.5, 2.0), (5.6, 3.0), (16.8, 3.4), (16.8, -4.6)):
        b.block((x, F1 - 0.29, z), (2.4, 0.08, 0.35), "lamp", sides="nsewd")

    # --- the stair, the corridor, the flats ---
    z_top = SZ - F1 * RUN
    b.floor(X0 + T, X1 - T, Z0 + T, Z1 - T, F1, "boards", holes=[(-SX - 0.06, SX + 0.06, z_top, SZ)], thick=0.24, under="plaster", edge="wood")
    old.stair(b, "z", SZ, z_top, -SX, SX, 0.04, F1, "boards")
    for x in (-SX - 0.08, SX + 0.08):
        old.rail(b, (x, F1, z_top), (x, F1, SZ), "iron")
    old.rail(b, (-SX - 0.08, F1, SZ + 0.06), (SX + 0.08, F1, SZ + 0.06), "iron")
    hall = lambda along, at, a, c, gaps=(): old.wall(b, along, at, a, c, top, "lined", [(u, w, F1, F1 + h) for u, w, h in gaps], bottom=F1, t=0.16, line="lined", base=F1)
    hall("x", -1.25, X0 + T, X1 - T, [(-16.5, 1.15, 2.2), (0.0, 1.9, 2.35), (15.5, 1.15, 2.2)])
    hall("x", -2.85, X0 + T, X1 - T, [(-11.0, 1.15, 2.2), (0.0, 1.4, 2.25), (11.0, 1.15, 2.2)])
    for x in (-7.5, 7.5):
        b.show("n", x - 0.5, x + 0.5, F1, F1 + 2.14, -1.25 - 0.11, b.doors["flat"])
    for x in (-11.4, 9.8):
        hall("z", x, -1.25, Z1 - T)
        hall("z", x, Z0 + T, -2.85)
    for x, z, s in ((-20.4, 4.0, 1), (13.0, 4.6, -1), (-7.4, 4.2, 1), (5.2, -5.4, -1), (18.6, -5.6, 1)):
        b.block((x, F1 + 0.26, z), (2.0, 0.5, 1.4), "wood", solid=True, pics={"u": k["bed"]})
        b.table_at(x + 3.0 * s, F1, z + 0.4, 1.2, 0.8)
        b.desks.chair(x + 3.0 * s, F1, z - 0.4, "s")
    for x in (-15.0, -5.0, 5.0, 15.0):
        b.block((x, top - 0.05, -2.05), (0.8, 0.08, 0.3), "lamp", sides="nsewd")

    notes = ("Post Street: a two-storey brick block of 1908, 46 x 15.4 m, parapet 8.25 m, its gable 9.2 m. Four shops with step-free "
             "doors: a coin laundry, a noodle takeaway, a shoe repairer's, a video shop on the corner. A 1.3 m street door and a "
             "stair serve six flats over them; an iron gallery and stair behind. Everything a door leads to can be walked. One image, "
             "1024 across, painted by the script; the brick is the role `wall`, for the game to tint. The rooms are a part of their "
             "own, `inside`.")

    def far(f):
        f.box(X0, X1, 0, PAR, Z0, Z1, "nsew", proud=0.6)
        f.poly([(X0, ROOF + 0.35, Z1), (X1, ROOF + 0.35, Z1), (X1, ROOF + 0.35, Z0), (X0, ROOF + 0.35, Z0)], (0, 1, 0), proud=0.4)
        f.box(-2.5, 2.5, ROOF, 9.17, Z1 - T, Z1, "nsewu", proud=0.4)
        for x in (-16.8, 15.4):
            f.box(x - 1.35, x + 1.35, 4.5, 7.15, Z1, Z1 + 0.7, "sewu", proud=0.3)
        f.poly([(-11.0, 3.12, za), (-2.1, 3.12, za), (-2.1, 2.3, zc), (-11.0, 2.3, zc)], (0, 1, 0.6), proud=0.4)
        f.box(-4.64, -4.16, 1.3, 9.2, Z0 - 0.52, Z0, "new", proud=0.2)
        f.box(-3.5, 4.8, F1 - 0.1, F1 + 1.0, Z0 - 1.25, Z0, "nu", proud=0.2, deep=0.3)
        f.poly([(9.2, 0, Z0 - 1.1), (4.6, F1, Z0 - 1.1), (4.6, F1 - 0.5, Z0 - 1.1), (8.6, 0, Z0 - 1.1)], (0, 0, -1), proud=0.2, deep=0.4)
    b.finish(notes, tints={"wall": "#ad6a4d"}, shots=(("front", 332, 13, 1.0), ("back", 152, 15, 1.0)), middle=(0.0, 3.6, 0.0), far=far,
             eyes=((-16.0, 1.7, 17.5, 10), (-5.0, 1.7, 15.5, 0), (6.5, 1.7, 15.0, 0), (16.0, 1.7, 17.0, 0), (-13.2, 1.7, 5.6, 40), (-4.4, 1.7, 5.4, 20), (3.3, 1.7, 5.8, 320), (12.4, 1.7, 6.4, 320), (0.0, 1.7, 6.9, 0), (-3.0, 5.9, -2.0, 90)))


if __name__ == "__main__":
    build()
