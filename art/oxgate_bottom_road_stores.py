"""Oxgate south side: the Bottom Road stores (`oxgate_bottom_road_stores`), the family over.

The last shop before the fairgrounds and the water. The grandfather cast the grey blocks of
the ground floor himself in 1912, in a machine he bought by post, and put a gambrel roof on
them because he had only ever built barns. Groceries in the main shop, bait, tackle and
things that float in the lean-to on the east, whose loading door is at the side. The family
live upstairs: up the outside stair behind, or out on the porch roof on a summer night.

The gambrel, the porch, the stair, the rings and what a body bumps into are shapes. Block, shingle, sashes, shelves of tins and
lettering are paint, in one image made here.

Game axes (x east, y up, z south), front +Z on Bottom Road, zero in the middle of the lot
(24 x 24 m).

    python3 art/build.py oxgate_bottom_road_stores
"""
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
from oc_game import bl
from oc_painter import ramp
from oc_painter_civic import Civic, inner_window, old, outer_window

NAME = "oxgate_bottom_road_stores"
T = 0.3
W, E, N, S = -8.5, 2.5, -7.0, 7.4            # the house
LE, LN, LS = 8.0, -5.4, 4.2                  # the lean-to
F1 = 3.9
EAVE, KNEE, RIDGE, IN, RX = 4.15, 7.0, 9.0, 1.35, -3.0
PROFILE = [(W, EAVE), (W + IN, KNEE), (RX, RIDGE), (E - IN, KNEE), (E, EAVE)]
D0, D1 = -3.4, 2.6                           # the long dormer on the east, from z to z
LEAN = [(E, 3.7), (LE, 2.85)]
WAY = (-2.0, 1.5, 0.0, 2.4)

PLAIN = {
    "trim": "#e6dcc0", "tin": "#8d9796", "door": "#b8452f", "door_b": "#6d8c96", "plaster": "#eadfc8", "wood": "#8a6440", "iron": "#2c2e30", "steel": "#b4b9ba", "white": "#e3e2da",
    "goods_a": "#c8a03a", "goods_b": "#3e6c97", "goods_c": "#b0463a", "goods_d": "#6d9a4c", "water": "#4f8291", "tube_a": "#e0763a", "tube_b": "#e5c945", "tube_c": "#4aa0b5",
    "cloth": "#e4e0d6", "cloth_b": "#a45a6a", "bed": "#7a86a8", "earth": "#4b3a2b", "greens": "#5f8a3a", "lamp": "#f6e7b0", "reveal": "#cfc4a8", "chimney": "#7d746a",
}


def tins(r, x0, x1, y, h, k):
    cv.tin_row(r, x0, x1, y, max(3, int((x1 - x0) / (0.17 + 0.05 * (k % 2)))), h)


def groceries(r, x0, y0, x1, y1):
    cv.shelves(r, x0 + 0.15, y0 + 0.35, x1 - 0.15, y1 - 0.25, 3, tins, back="#6b4c30")
    c = x0 + (x1 - x0) * 0.32
    for k in range(4):                                                          # oranges, in a pile
        for i in range(6 - k):
            r.fill("#d9772a", r.oval(c - 0.42 + 0.17 * i + 0.085 * k, y0 + 0.14 + 0.13 * k, 0.085, 0.085))
            r.light(r.oval(c - 0.45 + 0.17 * i + 0.085 * k, y0 + 0.17 + 0.13 * k, 0.03, 0.03), "#ffffff", 0.4)
    r.fill("#8a6440", r.box(x0, y0, x1, y0 + 0.07))
    if x1 - x0 > 2.5:
        r.fill("#efe8d6", r.box(x1 - 1.25, y0 + 0.10, x1 - 0.35, y0 + 0.62))
        r.letters("EGGS", x1 - 0.80, y0 + 0.36, 0.17, "#b0463a", thick=0.2, thin=0.14, gap=0.3, serif=False)
        r.letters("OURS", x1 - 0.80, y0 + 0.15, 0.12, "#33507a", thick=0.2, thin=0.14, gap=0.3, serif=False)
    cv.lamp_in(r, x0 + (x1 - x0) * 0.6, y1 - 0.45, y1)


def tackle(r, x0, y0, x1, y1):
    r.fill("#6f5a3e", r.box(x0, y0, x1, y1), 0.6)
    for i in range(7):                                                          # rods, reels
        x = x0 + 0.2 + 0.13 * i
        r.fill(("#b0463a", "#2c2e30", "#3e6c97")[i % 3], r.line(x, y0 + 0.1, x + 0.12, y1, 0.02))
        r.fill("#2c2e30", r.oval(x + 0.02, y0 + 0.42, 0.045, 0.06))
    for i, c in enumerate(("#4aa0b5", "#e0763a")):
        x, y = x0 + 1.42 + 0.46 * i, y0 + 0.86 - 0.12 * i
        r.fill(c, np.clip(r.oval(x, y, 0.27, 0.27) - r.oval(x, y, 0.12, 0.12), 0, 1))
        r.light(r.oval(x - 0.08, y + 0.17, 0.08, 0.04), "#ffffff", 0.5)
    for i in range(9):                                                          # flies and spoons on a card
        r.fill(("#e5c945", "#c8452e", "#d8dcda")[i % 3], r.oval(x0 + 1.25 + 0.10 * i, y0 + 0.26 + 0.05 * (i % 2), 0.03, 0.045))


def paint(b):
    k = {}

    def shingle(r):
        op.siding(r, "wall", board=0.18, worn=0.5)
        r.shade(((r.X / 0.17 + np.floor(r.Y / 0.18) * 0.41) % 1.0 < 0.09), "#77726b", 0.42)      # cut into shingles
        cv.runs(r, 24, r.mh, (0.4, 2.0), "#8c857c", 0.3)

    def lining(r):
        cv.lined(r, "#8fa08a", "#eadfc8", 1.0, matchboard=True, rail="#e6dcc0", top="#e6dcc0", skirting="#5a4636")

    def paper(r):                                                               # upstairs: paper with a sprig in it, older than the boy
        op.plaster(r, "#cfd3b0")
        g = ((r.X / 0.30 + 0.5 * (np.floor(r.Y / 0.26) % 2)) % 1.0 - 0.5) ** 2 * 1.3 + ((r.Y / 0.26) % 1.0 - 0.5) ** 2
        r.fill("#8fa47c", g < 0.035, 0.6)
        r.fill("#c98a72", g < 0.008, 0.8)
        r.shade(r.noise(1.2, 0.9) ** 2, op.STAIN, 0.3)
        r.fill("#e6dcc0", r.box(0, 0, r.mw, 0.18))
        r.shade(r.box(0, 0.18, r.mw, 0.21), op.STAIN, 0.6)
    cv.strips(b, 34, {
        "shingle_w": (3.0, 30, shingle, "wall", "zero"),
        "rock": (2.8, 34, lambda r: (cv.rock(r, "#a9a59b", 0.28, 0.56), cv.runs(r, 14, 2.8, colour="#6a6054")), "painted", "zero"),
        "lined": (3.7, 28, lining), "paper": (2.7, 28, paper),
        "boards": (1.4, 30, lambda r: cv.boards(r, "#8f6d49", 0.14)), "boards_up": (1.4, 30, lambda r: cv.boards(r, "#a37b4e", 0.12)),
        "matchboard": (2.8, 26, lambda r: cv.boards(r, "#a5845a", 0.16, upright=True)),
        "roof": (2.0, 30, lambda r: op.shingles(r, "#5a4a3e")), "tinroof": (2.0, 28, lambda r: cv.seamed(r, "#8d9796", 0.6, 10, "#7a4a2a")),
        "gravel": (1.6, 26, lambda r: (cv.ground(r, "#a69c87", crack=False), r.mottle(0.05, 0.05, 0.22)))})
    b.paints["tinroof"].slide, b.paints["paper"].over = 0.0, "plaster"             # seams run on; no second skirting up the slope

    red, white = "#b8452f", "#e6dcc0"
    inside = lambda w, h, cols, rows, **q: inner_window(b, w, h, cols, rows, frame=white, wall="#eadfc8", px=26, land="#7f8f5c", **q)
    in_wide, in_tall = inside(2.2, 1.5, 3, 2), inside(1.1, 1.3, 1, 2, seed=1.0)
    lace = lambda r, x0, y0, x1, y1: [r.fill("#efe9da", r.box(x0, y0 + 0.2, x0 + (x1 - x0) * 0.22, y1) + r.box(x1 - (x1 - x0) * 0.22, y0 + 0.2, x1, y1), 0.75)]
    ow = lambda w, h, cols, rows, frame=red, **q: outer_window(b, w, h, cols, rows, frame, white, px=38, joints=0, **q)
    b.windows = {
        (2.2, 1.4): (ow(2.2, 1.4, 3, 2, extra=lace, glow=0.35), in_wide), (1.15, 1.35): (ow(1.15, 1.35, 1, 2, extra=lace, blinds=(0.0,)), in_tall),
        (0.8, 1.05): (ow(0.8, 1.05, 1, 2, blinds=(0.45,), seed=2.0), in_tall), (1.2, 1.6): (ow(1.2, 1.6, 2, 2, blinds=(0.2, 0.2), seed=3.0), in_tall),
        (1.05, 0.85): (ow(1.05, 0.85, 2, 1, white, blinds=()), in_wide)}
    k["tackle"] = cv.shop_window(b, 2.2, 1.4, tackle, white, 3, px=42, name="tackle window", warm="#8a6e42")

    r = b.piece(E - W, F1, 40, name="shop front")                                 # the shop's front, under the porch, in one piece
    cv.rock(r, "#a9a59b", 0.28, 0.56)
    r.fill("#8a857b", r.box(0, 0, r.mw, 0.42), 0.5)
    for u, w, s, h in ((-5.9, 3.4, 0.8, 2.7), (0.75, 2.1, 0.8, 2.7)):
        x = u - W
        r.fill(white, r.box(x - w / 2 - 0.12, s - 0.14, x + w / 2 + 0.12, h + 0.16))
        r.raised(x - w / 2 - 0.12, s - 0.14, x + w / 2 + 0.12, h + 0.16, 0.03)
        r.shade(r.box(x - w / 2 - 0.1, s - 0.42, x + w / 2 + 0.1, s - 0.14) * ramp(r.Y, s - 0.42, s - 0.14), op.SOOT, 0.6)
        cv.show_window(r, x - w / 2, s, x + w / 2, h, groceries, red, 4 if w > 3 else 2, transom=0.36, warm="#94683a", seed=u)
    x = WAY[0] - W
    r.fill(white, r.box(x - 0.89, 0, x + 0.89, 2.56))
    r.raised(x - 0.89, 0, x + 0.89, 2.56, 0.03)
    for u, y, w, h, t, c, i in ((4.62, 1.45, 0.72, 0.95, "ICE", "#3e6c97", "#efe8d6"), (7.62, 1.35, 0.40, 0.62, "", "#b0463a", "#efe8d6"), (7.62, 2.05, 0.40, 0.40, "", "#c8a03a", "#3a2a22")):
        r.fill(c, r.box(u, y, u + w, y + h))                                      # tin signs by the door, one of them rusting
        r.raised(u, y, u + w, y + h, 0.025)
        if t:
            r.letters(t, u + w / 2, y + h * 0.55, 0.26, i, thick=0.24, thin=0.16, gap=0.24, serif=False)
            r.letters("COLD", u + w / 2, y + h * 0.18, 0.14, i, thick=0.2, thin=0.16, gap=0.24, serif=False)
        r.fill(op.RUST, r.noise(0.2, 0.2) * r.box(u, y, u + w, y + h * 0.5) > 0.6, 0.7)
    op.weather(r, 0.25, 0.5, 4)
    r.shade(r.box(0, 3.2, r.mw, F1), op.NIGHT, 0.45)
    k["front"] = r

    b.doors = {}
    for key, c, n in (("door", red, "shop door"), ("door_b", "#5d7f8a", "house door")):
        r = b.piece(1.0, 2.2, 38, name=n)
        cv.panel_door(r, c)
        b.doors[key] = r
    r = b.piece(2.3, 2.5, 32, name="sliding door")
    cv.boards(r, red, 0.23, upright=True)
    r.shade(r.noise(0.6, 1.2) ** 2, op.STAIN, 0.5)
    for q in (r.box(0, 0, 2.3, 0.16), r.box(0, 2.34, 2.3, 2.5), r.box(0, 0, 0.14, 2.5), r.box(2.16, 0, 2.3, 2.5), r.line(0.1, 0.12, 2.2, 2.4, 0.15)):
        r.shade(np.roll(q, 3, axis=0), op.NIGHT, 0.4)
        r.fill(white, q)
    k["slide"] = r
    r = b.piece(5.0, 0.62, 44, name="shop sign")
    cv.signboard(r, "BOTTOM ROAD STORES", "#efe8d6", red, edge="#33507a", serif=True)
    k["sign"] = r
    r = b.piece(1.7, 1.0, 40, name="road sign")
    cv.signboard(r, "BAIT", "#e5c945", "#33507a", second="RINGS   ICE   PIE", serif=False)
    k["bait"] = r
    r = b.piece(0.5, 3.8, 34, name="corner blocks")
    r.blocks("#8a867c", 0.5, 0.275, 0.03, "#55514a", vary=0.05, tints=("#7c786f", "#98938a"), chance=0.6, offset=0.0, lip=0.12)
    r.mottle(0.2, 0.13, 0.12)
    k["quoin"] = r

    r = b.piece(4.2, 1.75, 30, name="goods")
    cv.shelves(r, 0, 0, 4.2, 1.75, 4, tins)
    k["goods"] = r
    r = b.piece(3.6, 2.1, 30, name="cold cabinet")
    r.fill("#e3e2da")
    for i in range(3):
        x = 0.1 + 1.15 * i
        cv.shelves(r, x, 0.45, x + 1.08, 1.98, 4, lambda q, a, c, y, h, j: cv.tin_row(q, a, c, y, 8, h, ("#b0463a", "#4a7a46", "#7a4a26", "#e5c945", "#efe8d6")), back="#9fb4b4", wood="#c8ccc8")
        r.light(r.poly([(x + 0.2, 0.45), (x + 0.4, 0.45), (x + 0.75, 1.98), (x + 0.55, 1.98)]), "#ffffff", 0.22)
        r.fill("#8d9796", r.box(x + 1.0, 0.9, x + 1.05, 1.5))
    r.shade(r.box(0, 0, 3.6, 0.12), op.NIGHT, 0.7)
    k["cold"] = r
    r = b.piece(1.0, 0.6, 32, name="minnow tank")
    r.fill("#4f8291")
    r.light(r.box(0, 0.42, 1, 0.52), "#cfe4e4", 0.5)
    for i in range(22):
        x, y = r.rng.uniform(0.08, 0.92), r.rng.uniform(0.06, 0.40)
        r.fill("#d8dcd0", r.oval(x, y, 0.035, 0.012))
    r.fill("#2c2e30", r.box(0, 0.54, 1, 0.6))
    k["tank"] = r
    r = b.piece(1.4, 2.3, 30, name="fishing rods")
    cv.boards(r, "#a5845a", 0.16, upright=True)
    for i in range(8):
        x = 0.12 + 0.16 * i
        r.shade(r.line(x + 0.04, 0.05, x + 0.10, 2.2, 0.03), op.NIGHT, 0.25)
        r.fill(("#b0463a", "#2c2e30", "#3e6c97")[i % 3], r.line(x, 0.05, x + 0.06, 2.25, 0.03))
        r.fill("#c8ccc8", r.oval(x + 0.01, 0.42, 0.05, 0.07))
    k["rods"] = r
    for key, c in (("tube_a", "#e0763a"), ("tube_b", "#e5c945"), ("tube_c", "#4aa0b5")):
        r = b.piece(0.84, 0.84, 34, name="ring " + {"a": "orange", "b": "yellow", "c": "blue"}[key[-1]])
        cv.ring_face(r, c, "#efe8d6" if key != "tube_b" else "#c8452e")
        k[key] = r
    r = b.piece(1.6, 1.1, 30, name="ice chest")
    r.fill("#dfe4e2")
    r.fill("#3e6c97", r.box(0.1, 0.42, 1.5, 0.95))
    r.letters("ICE", 0.8, 0.52, 0.32, "#efe8d6", thick=0.26, thin=0.2, gap=0.3, serif=False)
    r.runs = [r.drip(x, 0.42, 0.3, 0.05, op.RUST, 0.6) for x in (0.3, 1.1, 1.3)]
    r.shade(r.box(0, 0, 1.6, 0.15), op.SOOT, 0.7)
    k["ice"] = r
    b.name_all(k)
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#8a6440", "#4f7a5c", "#3a2f26", px=34)
    b.tables = cv.tables(b, "#8a6440", "#4a3626", px=22)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04, F1], "trim", "trim", "wood"
    return k


def height(x):
    for (xa, ya), (xb, yb) in zip(PROFILE, PROFILE[1:]):
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return 0.0


def build():
    oc.reset()

    def loft_room(x, y, z):                                                     # under the gambrel, and in the dormer
        if not (N + 0.1 < z < S - 0.1 and W < x < E - 0.05 and F1 - 0.3 < y):
            return False
        return y < height(x) - 0.05 or (D0 + 0.05 < z < D1 - 0.05 and -0.4 < x < E - 0.2 and y < 6.55)
    rooms = [(W + 0.1, E - 0.1, 0.0, F1 + 0.1, N + 0.1, S - 0.1), loft_room,
             lambda x, y, z: E - 0.1 < x < LE - 0.1 and LN + 0.1 < z < LS - 0.1 and 0.0 <= y < 3.82 - (x - E) * 0.165]
    b = Civic(NAME, cv.Sheet(1024, 1700, seed=1912), rooms, px=38)
    k = paint(b)
    m = b.m
    wall, sheet, pad = old.wall, old.sheet, old.pad
    white = "trim"

    # --- the ground ---
    pad(b, W, E, N, S, "boards")
    pad(b, E, LE, LN, LS, "boards")
    b.skirt(W, E, N, S, "rock", out=0.05)
    b.skirt(E, LE, LN, LS, "rock", out=0.05, sides="nse")
    pad(b, W - 0.3, E + 0.4, S, 10.3, "boards_up")                                 # the porch's boards, flush
    b.pad(W - 0.3, 11.9, 10.3, 11.9, "gravel")
    b.pad(E + 0.4, 11.9, LS, 10.3, "gravel")
    b.pad(LE, 11.9, -9.6, LS, "gravel")
    b.pad(-7.6, LE, -9.6, N, "gravel")
    b.pad(E + 0.05, LE, N, LN, "gravel")
    b.pad(E + 0.05, E + 0.4, LS, S, "gravel")

    # --- the shop's walls: cast block, darker at the corners ---
    fz, bz, wx, ex = S - T / 2, N + T / 2, W + T / 2, E - T / 2
    in_w = b.windows[(2.2, 1.4)][1]
    front = [WAY, (-5.9, 3.4, 0.8, 2.7, in_w, in_w), (0.75, 2.1, 0.8, 2.7, in_w, in_w)]
    cv.front_on(b, "s", S, W, E, 0.0, k["front"], None, [WAY])
    b.wall("x", fz, W, E, 0.0, F1, 1, None, "lined", gaps=front, line_base=0.04)
    old.door(b, "x", fz, 1, WAY, m, leaves=2)
    back = [(-7.0, 1.1, 0.0, 2.2), (-1.2, 1.0, 1.3, 2.5)]
    wall(b, "x", bz, W, E, F1, "rock", back, line="lined", out=-1, glazed=back[1:])
    old.door(b, "x", bz, -1, back[0], m)
    side = [(4.4, 1.2, 1.0, 2.6), (0.6, 1.2, 1.0, 2.6), (-4.8, 0.9, 1.4, 2.5)]
    b.levels = [0.04]
    wall(b, "z", wx, N, S, EAVE, "rock", side, line="lined", out=-1, glazed=side)
    way_l, ge = (-0.4, 2.2, 0.0, 2.5), (6.0, 1.1, 1.0, 2.6)
    wall(b, "z", ex, N, S, EAVE, "rock", [way_l, ge], line="lined", out=1, glazed=[ge])
    b.levels = [0.04, F1]
    for x, z in ((W, S), (E, S), (W, N), (E, N)):                                  # the corners, from the second batch
        w, a = ("w", (x, x + 0.5)) if x < 0 else ("e", (x - 0.5, x))
        q = "s" if z > 0 else "n"
        b.show(q, *a, 0.0, 3.8, z + (0.02 if z > 0 else -0.02), k["quoin"])
        b.show(w, *((z - 0.5, z) if z > 0 else (z, z + 0.5)), 0.0, 3.8, x + (0.02 if x > 0 else -0.02), k["quoin"])
    b.block(((W + E) / 2, F1 - 0.05, S + 0.03), (E - W + 0.1, 0.2, 0.1), white, sides="sewd")

    # --- the house over it: gambrel gables in shingle ---
    gf = [(-4.7, 1.1, F1 + 0.05, F1 + 2.2), (-1.2, 2.2, F1 + 0.8, F1 + 2.2), (-6.7, 0.8, F1 + 0.9, F1 + 2.0), (-2.6, 0.9, 7.2, 8.1)]
    wall(b, "x", fz, W, E, PROFILE, "shingle_w", gf, bottom=F1, line="paper", out=1, glazed=gf[1:])
    old.door(b, "x", fz, 1, gf[0], m, leaf="door_b")
    gb = [(-4.8, 1.05, F1 + 0.05, F1 + 2.15), (-1.0, 1.3, F1 + 0.9, F1 + 2.2), (-7.0, 0.7, F1 + 1.0, F1 + 1.9)]
    wall(b, "x", bz, W, E, PROFILE, "shingle_w", gb, bottom=F1, line="paper", out=-1, glazed=gb[1:])
    old.door(b, "x", bz, -1, gb[0], m, leaf="door_b", hinge=-1)
    z0, z1 = N - 0.45, S + 0.6
    ox, oy = 0.42, 0.9                       # the eave's kick outwards and down
    sheet(b, [(W - ox, EAVE - oy + 0.35, z0), (W - ox, EAVE - oy + 0.35, z1), (W + IN, KNEE + 0.12, z1), (W + IN, KNEE + 0.12, z0)], 0.24, "roof", under="paper", edges=(0, 1, 3))
    sheet(b, [(W + IN, KNEE + 0.12, z0), (W + IN, KNEE + 0.12, z1), (RX, RIDGE + 0.12, z1), (RX, RIDGE + 0.12, z0)], 0.16, "roof", under="trim", edges=(1, 3))
    sheet(b, [(RX, RIDGE + 0.12, z0), (RX, RIDGE + 0.12, z1), (E - IN, KNEE + 0.12, z1), (E - IN, KNEE + 0.12, z0)], 0.16, "roof", under="trim", edges=(1, 3))
    for a, c in ((z0, D0), (D1, z1)):
        sheet(b, [(E - IN, KNEE + 0.12, a), (E - IN, KNEE + 0.12, c), (E + ox, EAVE - oy + 0.35, c), (E + ox, EAVE - oy + 0.35, a)], 0.24, "roof", under="paper", edges=(1, 2, 3))
    # the long dormer
    dx = E - 0.12
    dg = [(-2.2, 1.2, F1 + 0.9, F1 + 2.2), (-0.6, 1.2, F1 + 0.9, F1 + 2.2), (1.6, 0.9, F1 + 1.1, F1 + 2.2)]
    b.levels = [F1]
    wall(b, "z", dx, D0, D1, 6.6, "shingle_w", dg, bottom=EAVE - 0.3, line="paper", out=1, t=0.22, glazed=dg)
    for z in (D0 + 0.08, D1 - 0.08):
        old.loft(b, [(E - IN - 0.1, 6.9, z - 0.08), (E - 0.02, 4.1, z - 0.08), (E - 0.02, 6.6, z - 0.08), (E - IN - 0.1, 7.1, z - 0.08)],
                 [(E - IN - 0.1, 6.9, z + 0.08), (E - 0.02, 4.1, z + 0.08), (E - 0.02, 6.6, z + 0.08), (E - IN - 0.1, 7.1, z + 0.08)], m["shingle_w"], solid=True)
    sheet(b, [(-0.4, 7.95, D0 - 0.25), (-0.4, 7.95, D1 + 0.25), (E + 0.4, 6.62, D1 + 0.25), (E + 0.4, 6.62, D0 - 0.25)], 0.16, "roof", under="trim")
    b.block((-6.0, 8.9, -3.8), (0.75, 3.0, 0.75), "chimney", solid=True)
    b.block((-6.0, 10.45, -3.8), (0.95, 0.14, 0.95), "trim", sides="nsewud")
    # a tin fish for a weathervane
    b.block((RX, RIDGE + 0.75, 5.2), (0.05, 1.3, 0.05), "iron", sides="nsew")
    fish = [(RX - 0.75, 10.35), (RX - 0.1, 10.1), (RX + 0.4, 10.33), (RX + 0.75, 10.1), (RX + 0.75, 10.65), (RX + 0.4, 10.4), (RX - 0.1, 10.62)]
    for s in (-1, 1):
        b.poly([(x, y, 5.2 + 0.03 * s) for x, y in (fish[0], fish[1], fish[2], fish[5], fish[6])], "goods_a", look=(0, 0, s))
        b.poly([(x, y, 5.2 + 0.03 * s) for x, y in fish[2:6]], "goods_a", look=(0, 0, s))

    # --- the porch, and the family's evening seats on top of it ---
    pz = 10.2
    px0, px1 = (W + E) / 2 + 0.05 - (E - W + 0.6) / 2, (W + E) / 2 + 0.05 + (E - W + 0.6) / 2
    b.floor(px0, px1, S - 0.1, pz + 0.1, F1 - 0.07, "boards_up", thick=0.18, under="trim")
    b.block(((px0 + px1) / 2, F1 - 0.29, pz + 0.04), (px1 - px0, 0.44, 0.12), "trim", sides="nsewd")
    for x in (px0, px1):
        b.rect("w" if x < 0 else "e", S, pz + 0.1, F1 - 0.25, F1 - 0.07, x, "trim")
    for x in (W + 0.1, -4.9, -0.7, E + 0.1):
        b.block((x, 2.0, pz - 0.05), (0.18, 3.0, 0.18), "trim", sides="nsew")
        b.hit((x, 1.75, pz - 0.05), (0.18, 3.5, 0.18))
        b.block((x, 0.35, pz - 0.05), (0.32, 0.7, 0.32), "chimney")
    for p, q in (((W - 0.1, F1 - 0.07, S + 0.1), (W - 0.1, F1 - 0.07, pz)), ((W - 0.1, F1 - 0.07, pz), (E + 0.2, F1 - 0.07, pz)), ((E + 0.2, F1 - 0.07, pz), (E + 0.2, F1 - 0.07, S + 0.1))):
        b.rail(p, q, "trim", every=2.0, bars=2)
    b.desks.chair(-6.8, F1 - 0.07, 9.0, "s")
    b.desks.chair(-6.0, F1 - 0.07, 9.1, "s")
    b.block((-2.9, F1 + 0.1, 8.9), (0.7, 0.34, 0.5), "goods_b")                    # the cooler
    b.block((-3.2, 3.2, pz + 0.11), (5.0, 0.6, 0.06), "trim", pics={"s": k["sign"]}, sides="nsewud")

    # --- the lean-to: tackle in front, the stock room behind, the loading door at the side ---
    lz = LS - T / 2
    b.levels = [0.04]
    lf = [(3.6, 1.1, 0.0, 2.2), (6.1, 2.2, 0.9, 2.3)]
    show = lf[1] + (k["tackle"], in_w)
    wall(b, "x", lz, E, LE, LEAN, "shingle_w", [lf[0], show], line="matchboard", out=1)
    old.door(b, "x", lz, 1, lf[0], m, leaf="door_b")
    gl = (5.2, 1.0, 1.4, 2.2)
    wall(b, "x", LN + T / 2, E, LE, LEAN, "shingle_w", [gl], line="matchboard", out=-1, glazed=[gl])
    load, gs = (-3.0, 2.4, 0.0, 2.5), (2.0, 1.2, 1.2, 2.2)
    wall(b, "z", LE - T / 2, LN, LS, 2.88, "shingle_w", [load, gs], line="matchboard", out=1, glazed=[gs])
    b.block((LE + 0.09, 2.62, -0.9), (0.08, 0.1, 6.4), "iron", sides="nsewud")       # the rail, the door slid along it
    b.block((LE + 0.07, 1.3, -0.6), (0.08, 2.5, 2.3), "door", solid=True, pics={"e": k["slide"]}, sides="nseu")
    sheet(b, [(E, 3.98, LN - 0.35), (E, 3.98, LS + 0.45), (LE + 0.45, 3.0, LS + 0.45), (LE + 0.45, 3.0, LN - 0.35)], 0.14, "tinroof", under="wood", edges=(1, 2, 3))
    b.block((LE + 1.4, 0.18, -3.0), (1.7, 0.36, 2.0), "wood", solid=True)           # pallets under the hoist
    b.block((LE + 1.4, 0.6, -3.2), (1.1, 0.5, 0.9), "goods_d", solid=True)
    b.beam((LE, 2.75, -3.0), (LE + 1.5, 2.75, -3.0), 0.12, 0.14, m["iron"])
    b.block((LE + 1.4, 2.2, -3.0), (0.04, 1.0, 0.04), "iron", sides="nsew")

    # --- inside: the grocery ---
    old.floor(b, (W + T, E - T, N + T, S - T), F1, "boards_up", under="trim", thick=0.24)
    for z in (-3.4, 2.0):
        b.block(((W + E) / 2, F1 - 0.4, z), (E - W - 0.6, 0.34, 0.28), "wood", sides="nsd")
        b.post(-3.6, z, 0.03, 3.49, 0.26, "wood")

    def stock(x, z, sx, sz, rows, u):
        """A shelf unit: its two long sides are the picture, starting u metres along it."""
        h = 0.4 + rows * 0.45
        g = k["goods"].uv(u, 0, min(4.2, u + sz), min(1.75, h))
        b.block((x, 0.04 + h / 2, z), (sx, h, sz), "wood", solid=True, pics={"e": g, "w": g})
    stock(-5.4, 0.2, 0.9, 4.2, 3, 0.0)
    stock(-1.7, -0.6, 0.9, 3.4, 3, 0.7)
    stock(W + T + 0.3, -3.3, 0.55, 3.0, 4, 1.1)
    b.table_at(-6.4, 0.0, 5.0, 2.4, 0.7, 1.05)                                     # the counter, where he can see the road
    b.block((-7.1, 1.2, 5.0), (0.45, 0.32, 0.4), "iron")
    b.seen.lathe(bl((-5.8, 0, 5.0))[:2], [(1.05, 0.14), (1.4, 0.14), (1.46, 0.1)], 7, m["water"])   # pickled eggs
    b.block((-3.6, 1.05, N + T + 0.4), (3.6, 2.1, 0.75), "white", solid=True, pics={"s": k["cold"]})  # the cooler along the back
    b.block((0.9, 0.45, 4.6), (1.0, 0.9, 1.8), "white", solid=True)                 # ice cream
    b.block((1.6, 0.6, -4.6), (0.9, 1.2, 1.4), "iron", solid=True)                  # the stove, two chairs that are always taken
    b.block((1.6, 2.5, -4.6), (0.2, 2.6, 0.2), "iron", sides="nsew")
    b.desks.chair(0.4, 0.04, -4.1, "e")
    b.desks.chair(0.5, 0.04, -5.2, "e")
    for x, z in ((-6.4, 3.6), (-3.4, 4.4), (-3.4, -1.0), (0.2, 1.8)):
        b.seen.lathe(bl((x, 0, z))[:2], [(2.75, 0.26), (3.0, 0.08)], 6, m["lamp"])
        b.block((x, 3.35, z), (0.03, 0.7, 0.03), "iron", sides="nsew")
    # the tackle shop: tanks of minnows, rods, rings to hire
    wall(b, "x", -1.6, E, LE - T, [(E, 3.6), (LE - T, 2.8)], "matchboard", [(3.6, 1.2, 0.0, 2.2)], t=0.14, line="matchboard")
    for x in (6.0, 7.1):
        b.block((x, 0.36, -0.9), (1.0, 0.7, 0.9), "wood", solid=True, sides="nsewu")
        b.block((x, 1.0, -0.9), (0.95, 0.6, 0.8), "iron", solid=True, pics=dict.fromkeys("nsew", k["tank"]))
    b.show("w", -0.05, 1.35, 0.06, 2.36, LE - T - 0.03, k["rods"])
    b.table_at(4.9, 0.0, 1.9, 1.9, 0.6, 1.0)
    b.block((4.9, 1.08, 1.9), (0.7, 0.16, 0.4), "goods_d")
    for i, r in enumerate(("tube_a", "tube_b", "tube_c")):
        b.disc("e", (E + 0.04, 2.0 + 0.25 * (i % 2), 1.6 + 0.85 * i), 0.4, None, 8, uv=k[r])
    for x, z, h, r in ((6.6, -4.4, 1.5, "goods_a"), (5.5, -4.6, 0.9, "goods_c"), (3.3, -4.3, 1.2, "white"), (4.3, -4.7, 0.6, "goods_b")):
        b.block((x, h / 2 + 0.04, z), (0.9, h, 0.8), r, solid=True)

    # --- upstairs: living room and kitchen in front, a passage, two bedrooms, a bath ---
    b.levels = [0.04, F1]
    cy = 6.6
    b.block((RX, cy + 0.06, (N + S) / 2), (E - W - 2 * IN + 0.2, 0.12, S - N - 0.6), "plaster", solid=True, sides="d")
    top = [(W + 0.3, 4.6), (W + IN - 0.05, cy), (E - IN + 0.1, cy), (E - 0.22, cy)]

    def part(z, a, c, gaps):
        wall(b, "x", z, a, c, top, "paper", [(u, w, F1, F1 + 2.1) for u, w in gaps], bottom=F1, t=0.12, line="paper", base=F1)
    part(1.0, W + 0.35, E - 0.24, [(-4.1, 1.1)])
    for x, z_a, z_c, gaps in ((-5.2, N + T, 1.0, [(-5.4, 1.0), (-0.8, 1.0)]), (-3.2, N + T, 1.0, [(-2.2, 1.0)])):
        b.wall("z", x, z_a, z_c, F1, cy, 1, "paper", "paper", [(u, w, F1, F1 + 2.1) for u, w in gaps], t=0.12, base=F1, line_base=F1)
    part(-3.4, W + 0.35, -5.2, [])

    def bed(x, z, w, r):
        b.block((x, F1 + 0.25, z), (w, 0.5, 2.0), "bed" if r else "cloth_b", solid=True)
        b.block((x, F1 + 0.54, z - 0.75), (w - 0.2, 0.12, 0.4), "cloth")
        b.block((x, F1 + 0.5, z - 1.02), (w, 1.0, 0.08), "wood")
    bed(-0.6, -5.4, 1.5, True)
    bed(1.1, -0.4, 0.95, False)
    b.block((-2.8, F1 + 0.9, -5.4), (0.55, 1.8, 1.2), "wood", solid=True)
    bed(-6.9, -0.6, 0.95, True)                                                  # the boy's
    b.block((-6.6, F1 + 0.3, -6.0), (1.6, 0.56, 0.75), "white", solid=True)       # the bath, under the slope
    b.block((-5.6, F1 + 0.22, -4.0), (0.4, 0.44, 0.5), "white")
    b.block((-0.4, F1 + 0.45, 1.5), (3.6, 0.9, 0.65), "trim", solid=True)         # the kitchen
    b.block((-1.4, F1 + 0.92, 1.5), (0.7, 0.04, 0.5), "iron")
    b.block((1.5, F1 + 0.8, 1.9), (0.7, 1.6, 0.7), "white", solid=True)
    b.table_at(-0.2, F1, 4.3, 1.6, 1.0)
    for x, z, w in ((-0.6, 5.2, "n"), (0.3, 5.2, "n"), (-0.3, 3.4, "s"), (1.0, 4.3, "w")):
        b.desks.chair(x, F1, z, w)
    b.block((-6.6, F1 + 0.22, 2.4), (2.2, 0.44, 0.9), "cloth_b", solid=True)      # the couch looks at the road
    b.block((-6.6, F1 + 0.55, 1.98), (2.2, 0.6, 0.22), "cloth_b")
    b.rect("u", -7.6, -5.2, 3.5, 5.3, F1 + 0.02, "goods_b")
    for x, z in ((-6.0, 4.4), (0.0, 4.3), (-4.2, -2.6), (-0.8, -3.0), (-6.4, -1.8)):
        b.block((x, cy - 0.10, z), (0.36, 0.18, 0.36), "lamp", sides="nsewd")

    # --- the outside stair, up to the back door ---
    sz0, sz1 = N - 1.45, N - 0.2
    old.stair(b, "x", 1.9, -3.8, sz0, sz1, 0.04, F1, "wood")
    b.block((-4.8, F1 - 0.1, (sz0 + sz1) / 2 + 0.1), (2.0, 0.2, sz1 - sz0 + 0.2), "wood", solid=True, sides="nsewud")
    for x, z in ((-5.7, sz0 + 0.1), (-3.9, sz0 + 0.1), (-0.9, sz0 + 0.08)):
        b.post(x, z, 0.0, F1 - 0.2 if x < -3 else 1.6, 0.14, "wood")
    b.rail((1.9, 0.04, sz0 + 0.04), (-3.8, F1, sz0 + 0.04), "trim", every=1.8)
    b.rail((-3.8, F1, sz0 + 0.04), (-5.76, F1, sz0 + 0.04), "trim", every=2.0)
    b.rail((-5.76, F1, sz0 + 0.04), (-5.76, F1, sz1), "trim")
    b.slope([(-5.9, F1 + 2.75, N), (-3.7, F1 + 2.75, N), (-3.7, F1 + 2.4, N - 1.3), (-5.9, F1 + 2.4, N - 1.3)], "tinroof", under="trim", edge="trim", thick=0.08, solid=False)

    # --- outside: ice, a bench, rings on the porch, washing, beans ---
    b.block((-7.5, 0.55, S + 0.5), (1.6, 1.1, 0.75), "white", solid=True, pics={"s": k["ice"]})      # the ice chest
    b.block((-3.95, 0.44, S + 0.45), (1.7, 0.07, 0.42), "wood", sides="nsewud")
    b.block((-3.95, 0.75, S + 0.27), (1.7, 0.35, 0.05), "wood")
    b.block((-3.95, 0.2, S + 0.45), (1.4, 0.42, 0.08), "iron", sides="nsew")
    b.hit((-3.95, 0.24, S + 0.45), (1.7, 0.48, 0.42))
    for i, (x, r) in enumerate(((-0.2, "tube_a"), (0.75, "tube_c"), (1.6, "tube_b"))):    # hung from the porch
        cv.float_ring(b, (x, 2.75 - 0.12 * (i % 2), pz - 0.4), 0.42, "s", k[r], r)
        b.block((x, 3.38, pz - 0.4), (0.03, 0.5, 0.03), "iron", sides="nsew")
    for i, r in enumerate(("tube_b", "tube_a", "tube_a", "tube_c")):             # and stacked by the tackle door
        cv.float_ring(b, (5.3 + 0.05 * (i % 2), 0.15 + 0.2 * i, LS + 0.75), 0.5, "u", k[r], r, deep=0.2)
    b.hit((5.3, 0.42, LS + 0.75), (0.9, 0.84, 0.9))
    b.post(9.6, 10.9, 0.0, 3.0, 0.14, "trim")                                     # the board by the road
    b.block((9.6, 2.5, 10.9), (0.2, 1.0, 1.7), "trim", pics={"e": k["bait"], "w": k["bait"]}, sides="nsewud")
    for z in (-9.6, 1.4):                                                        # the washing
        b.post(-10.2, z, 0.0, 2.0, 0.1, "wood")
    b.beam((-10.2, 1.95, -9.6), (-10.2, 1.95, 1.4), 0.02, 0.02, m["iron"])
    for z, w, h, r in ((-8.4, 1.4, 1.2, "cloth"), (-6.8, 0.6, 0.7, "tube_c"), (-5.9, 0.6, 0.8, "cloth_b"), (-4.0, 1.7, 1.2, "cloth"), (-1.2, 0.5, 0.6, "goods_a")):
        b.block((-10.2, 1.95 - h / 2, z), (0.03, h, w), r, sides="ew")
    b.block((-10.4, 0.12, 5.4), (2.2, 0.24, 4.4), "earth", solid=True)            # beans
    for i in range(4):
        z = 3.9 + i * 1.0
        b.beam((-11.0, 0.2, z), (-10.4, 1.7, z), 0.03, 0.03, m["wood"])
        b.beam((-9.8, 0.2, z), (-10.4, 1.7, z), 0.03, 0.03, m["wood"])
        if i != 2:
            b.seen.lathe(bl((-10.4, 0, z))[:2], [(0.25, 0.45), (0.9, 0.32), (1.5, 0.0)], 5, m["greens"], turn=30)
    for x, z in ((5.4, -7.2), (6.6, -7.0)):
        b.block((x, 0.5, z), (0.8, 1.0, 0.8), "tin", solid=True)
        b.block((x, 1.04, z), (0.86, 0.08, 0.86), "iron")

    notes = ("Oxgate south side: the Bottom Road stores on a lot of 24 x 24 m. A grocery in rock-faced concrete block with a "
             "blue-shingled gambrel house over it (9.0 m, a long dormer on the east side only) and a tin-roofed lean-to for bait, "
             "tackle and swimming rings, whose 2.4 m sliding loading door is at the side. Step-free 1.5 m doors under the porch, "
             "a 1.1 m door to the tackle shop. The flat is walkable: up the outside stair behind (34 degrees), kitchen and "
             "living room, two bedrooms, a bath, and out on the porch roof. Washing, beans, a tin fish on the ridge. One image, 1024 "
             "across, painted by the script; the shop's front is one piece of it. The shingle is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.poly([(W, 0, S), (E, 0, S), (E, F1, S), (W, F1, S)], (0, 0, 1), proud=0.3)
        for z, s in ((S, 1), (N, -1)):
            y0 = F1 if s > 0 else 0.0
            f.poly([(W, y0, z), (E, y0, z), (E, EAVE, z), (W, EAVE, z)] if s < 0 else [(W, F1, z), (E, F1, z), (E, EAVE, z), (W, EAVE, z)], (0, 0, s), proud=0.3)
            f.poly([(W, EAVE, z), (E, EAVE, z), (E - IN, KNEE, z), (W + IN, KNEE, z)], (0, 0, s), proud=0.3)
            f.poly([(W + IN, KNEE, z), (E - IN, KNEE, z), (RX, RIDGE, z)], (0, 0, s), proud=0.3)
        f.box(W, E, 0, 3.6, N, S, "w")
        f.poly([(E, 0, LS), (E, 0, S), (E, 3.6, S), (E, 3.6, LS)], (1, 0, 0), proud=0.3)
        for x0, y0, x1, y1, w in ((W - ox, 3.6, W + IN, KNEE + 0.12, (-1, 0.5, 0)), (W + IN, KNEE + 0.12, RX, RIDGE + 0.12, (-0.4, 1, 0)), (RX, RIDGE + 0.12, E - IN, KNEE + 0.12, (0.4, 1, 0)), (E - IN, KNEE + 0.12, E + ox, 3.6, (1, 0.5, 0))):
            f.poly([(x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0)], w, proud=0.6)
        f.box(E - 0.5, E, 4.3, 6.6, D0, D1, "nse", deep=0.6, proud=0.3)
        f.poly([(-0.4, 8.0, D0 - 0.2), (-0.4, 8.0, D1 + 0.2), (E + 0.35, 6.65, D1 + 0.2), (E + 0.35, 6.65, D0 - 0.2)], (0.5, 1, 0))
        f.box(px0, px1, 3.4, 3.83, S, pz + 0.1, "ewu", deep=0.5)
        f.box(px0, px1, 2.9, 3.83, S, pz + 0.12, "s", deep=0.4, proud=0.2)
        f.box(E, LE, 0, 2.9, LN, LS, "nse", proud=0.3)
        for z, s in ((LS, 1), (LN, -1)):
            f.poly([(E, 2.9, z), (LE, 2.9, z), (E, 3.85, z)], (0, 0, s), proud=0.3)
        f.poly([(E, 4.0, LN - 0.3), (E, 4.0, LS + 0.4), (LE + 0.4, 3.0, LS + 0.4), (LE + 0.4, 3.0, LN - 0.3)], (0.2, 1, 0))
        f.box(-6.4, -5.6, 7.6, 10.4, -4.2, -3.4, "nsewu")
        f.poly([(1.9, 0, sz0), (-3.8, 0, sz0), (-3.8, F1, sz0), (1.9, 0.2, sz0)], (0, 0, -1), deep=0.8)
    b.finish(notes, tints={"wall": "#7b9ba6"}, shots=(("front", 38, 12, 1.1), ("back", 212, 18, 1.1)), middle=(0.0, 3.6, 0.0), far=far,
             eyes=((-2.0, 1.7, 14.0, 0), (6.0, 1.7, 9.5, 340), (-2.2, 1.7, 6.4, 330), (-4.6, 5.6, 6.6, 300), (5.4, 1.7, 3.4, 10), (-4.2, 5.6, 0.4, 340)))


if __name__ == "__main__":
    build()
