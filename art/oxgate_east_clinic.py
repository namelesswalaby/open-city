"""Oxgate east side: the clinic, painted (`oxgate_east_clinic`).

    python3 art/build.py oxgate_east_clinic

An outpatient clinic of 1994, 21.6 x 16.5 m with its ambulance bay: cream brick with two blue courses, a blue
metal canopy over the patients' door, a taller wing of consulting rooms stepping forward to the east, and a high
canopy on the west side where the ambulances back in. Through either door: a waiting room, a desk, a corridor wide
enough for a trolley, three rooms with couches.

Volumes, canopies, posts, planter, tank, couches and chairs are shapes. Window frames, blinds, the cross, the
donor's plaque, cupboards, posters and lettering are paint.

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

NAME = "oxgate_east_clinic"
X0, XE, X1, Z0, Z1, EZ = -9.0, 6.4, 12.6, -8.0, 7.6, 8.5       # the main part, the east wing's west side, its front
T = 0.30
CEIL, ROOF, PAR, TALL = 4.0, 4.3, 4.95, 5.45

PLAIN = {
    "blue": "#2e546e", "pale": "#efede6", "steel": "#5c666e", "dark": "#2d3338", "plaster": "#eceae2", "teal": "#2e7d78", "wood": "#8f6b47", "chair": "#386282", "white": "#e5e8ea", "hazard": "#d6a52e", "red": "#b8352f",
    "lamp": "#f5efd0", "reveal": "#b8ad94", "frame": "#2d3338", "soil": "#3a2e22", "couch": "#3a928b",
}


def waiting(r, x0, y0, x1, y1):
    """The waiting room from the street: pale walls, tube lights, heads over the chairs' backs, a fern."""
    r.fill("#cdd3cd", r.box(x0, y0, x1, y1), 0.75)
    r.fill("#7fa8a4", r.box(x0, y0, x1, y0 + 0.75))
    for x in np.arange(x0 + 0.3, x1, 1.5):
        r.fill("#fffbe8", r.poly([(x, y1 - 0.12), (x + 0.8, y1 - 0.12), (x + 0.7, y1 - 0.22), (x + 0.1, y1 - 0.22)]))
    for i, (x, w, t) in enumerate(((0.85, 0.62, "SMOKING"), (3.85, 0.55, "KNEES"), (5.4, 0.62, "SOUP"))):
        q = x0 + x
        r.fill("#f5f0e0", r.box(q - w / 2, y0 + 1.05, q + w / 2, y0 + 1.75))
        r.letters(t, q, y0 + 1.52, 0.12, "#b8352f", thick=0.22, thin=0.17, gap=0.2, serif=False)
        r.fill(("#7a8a8c", "#d9a07a", "#c98a2c")[i], r.oval(q, y0 + 1.27, 0.16, 0.14))
    for i, x in enumerate(np.arange(x0 + 0.35, x1 - 0.2, 0.58)):
        r.fill("#386282", r.box(x - 0.22, y0, x + 0.22, y0 + 0.42))
        if i % 3 != 1:                                                         # who is waiting
            c = ("#6b4a34", "#d8b08c", "#a87a5a", "#e0c0a0")[i % 4]
            r.fill(("#8c3f3a", "#4a5a44", "#c9b98e", "#5a4a6a")[(i * 3) % 4], r.box(x - 0.19, y0 + 0.2, x + 0.19, y0 + 0.62))
            r.fill(c, r.oval(x, y0 + 0.78, 0.10, 0.13))
            r.fill(("#2a201a", "#b8b0a4", "#5a3a22")[i % 3], r.oval(x, y0 + 0.85, 0.11, 0.09))


def paint(b):
    k = {}

    def cream(r):
        op.brick(r, "wall")
        cv.runs(r, 12, r.mh, (0.4, 1.6), "#9a8f78", 0.3)

    def courses(r):                                                             # the top of every wall: two courses of blue brick
        op.brick(r, "wall")
        r.fill("#3a6480", r.box(0, 0.55, r.mw, 0.70) + r.box(0, 0.85, r.mw, 0.93), 0.9)
        cv.runs(r, 14, r.mh, (0.3, 1.0), "#9a8f78", 0.35)

    def room(r):
        cv.lined(r, "#a8c4c0", "#eceae2", 1.1, matchboard=False, rail="#8f6b47", top="#d8d6cc", skirting="#5c666e")
        r.fill("#2e546e", r.box(0, 1.35, r.mw, 1.42))                             # follow the blue line
    cv.strips(b, 26, {
        "brick": (3.4, 34, cream, "wall", "zero"), "band": (1.45, 34, courses, "wall", "zero"),
        "base": (1.6, 28, lambda r: op.brick(r, "#8a7d66"), "painted", "zero"), "lined": (3.96, 30, room),
        "floor": (1.6, 30, lambda r: (cv.tiles(r, "#cdd5d3", "#c2ccca", 0.4), r.light(r.noise(1.3, 0.4) ** 2, "#ffffff", 0.35), r.shade(r.noise(0.9, 0.7) ** 2, op.STAIN, 0.18)), "painted", "zero"),
        "paving": (1.5, 28, lambda r: cv.ground(r, "#a09d94", joint=1.5)), "asphalt": (1.5, 26, lambda r: cv.ground(r, "#4f5053")), "roof": (2.0, 24, cv.felt),
        "seam": (1.4, 30, lambda r: cv.seamed(r, "#34607c", every=0.45, stain="#22384a"))})
    b.paints["floor"].slide = 0.0

    k["wait"] = cv.shop_window(b, 6.2, 2.3, waiting, "#2d3338", 4, px=46, trim="#d9d2bf", sill=0.12, head=0.14, sides=0.08, name="waiting room window", seed=0.6, warm="#c9d0c4", dark="#66706c", floor="#aab2ac")
    k["in"] = inner_window(b, 3.1, 2.3, 2, 1, frame="#2d3338", wall="#eceae2", px=22, meet=None, seed=1.0, land="#8d8878", name="window inside")
    b.windows = {}

    def blind(r, x0, y0, x1, y1):                                                # frosted to head height: these are consulting rooms
        m = r.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y0 + (y1 - y0) * 0.62)
        r.fill("#b9cdd0", m, 0.92)
        r.light(m * r.noise(0.5, 0.7), "#ffffff", 0.3)
        r.shade(m * ((r.Y / 0.12) % 1.0 < 0.12), "#6f8a90", 0.4)
    frost = outer_window(b, 1.1, 1.7, 1, 2, "#2d3338", "#d9d2bf", px=42, blinds=(0.0,), seed=1.0, glow=0.5, extra=blind, meet=0.64, joints=0, name="consulting room window")
    wide = outer_window(b, 1.5, 1.6, 2, 2, "#2d3338", "#d9d2bf", px=42, blinds=(0.0, 0.0), seed=2.0, glow=0.3, extra=blind, meet=0.64, joints=0, name="wide window")
    pane = inner_window(b, 1.2, 1.65, 1, 2, frame="#2d3338", wall="#eceae2", px=26, meet=0.64, seed=2.0, name="small window inside")
    for q in ((1.05, 1.7), (1.1, 1.7), (1.2, 1.55)):
        b.windows[q] = (frost, pane)
    for q in ((1.6, 1.7), (1.4, 1.6), (1.4, 1.55)):
        b.windows[q] = (wide, pane)

    r = b.piece(5.0, 0.42, 52, name="patients' sign")
    cv.signboard(r, "EAST SIDE CLINIC", "#efede6", "#2e546e", edge="#2e546e", serif=False)
    k["sign"] = r
    r = b.piece(4.8, 0.42, 44, name="ambulance sign")
    cv.signboard(r, "AMBULANCES  AND NOBODY ELSE", "#efede6", "#b8352f", edge="#b8352f", serif=False)
    k["amb"] = r
    r = b.piece(1.3, 1.3, 44, name="cross")
    r.fill("#efede6")
    r.fill("#2e7d78", r.box(0.05, 0.05, 1.25, 1.25))
    r.fill("#efede6", np.maximum(r.box(0.50, 0.18, 0.80, 1.12), r.box(0.18, 0.50, 1.12, 0.80)))
    k["cross"] = r
    r = b.piece(0.86, 0.62, 90, name="donor's plaque")
    r.fill("#6b533b")
    r.fill("#c9a95a", r.box(0.04, 0.04, 0.82, 0.58))
    r.raised(0.05, 0.05, 0.81, 0.57, 0.012)
    for i, (t, h) in enumerate((("THIS DOOR", 0.09), ("WAS A GIFT", 0.075), ("THE HINGES", 0.075), ("WERE EXTRA", 0.075))):
        r.letters(t, 0.43, 0.44 - 0.12 * i, h, "#3a2a1a", thick=0.2, thin=0.15, gap=0.22, serif=False)
    k["plaque"] = r
    r = b.piece(0.76, 2.4, 40, name="sliding door")
    r.fill("#2d3338")
    r.fill("#46606a", r.box(0.07, 0.12, 0.69, 2.3))
    r.light(r.poly([(0.1, 0.2), (0.3, 0.2), (0.66, 2.2), (0.46, 2.2)]), "#d6e6ea", 0.4)
    r.fill("#efede6", r.box(0.07, 1.2, 0.69, 1.28))
    k["slide"] = r
    r = b.piece(6.3, 0.95, 30, name="hedge")
    cv.leaves(r, 0.0, ("#4b733b", "#5f8a48", "#3a5c2e", "#76a05a"), ("#d8c8d8", "#c98aa0"), 0.09, 900)
    k["hedge"] = r

    r = b.piece(3.4, 1.08, 40, name="reception desk")
    r.fill("#8f6b47")
    r.mottle(1.4, 0.15, 0.1)
    for i in range(4):
        r.raised(0.05 + 0.84 * i, 0.12, 0.83 + 0.84 * i, 0.9, 0.03)
    r.fill("#2e546e", r.box(0, 0.98, 3.4, 1.08))
    q = r.cut(0.95, 0.34, 2.45, 0.76, name="desk sign")
    cv.signboard(q, "TAKE A NUMBER", "#efede6", "#2e546e", second="NOW SERVING 12", serif=False)
    k["desk"] = r
    r = b.piece(2.3, 0.86, 34, name="chairs")
    r.fill("#3a3f42", r.box(0, 0, 2.3, 0.36))
    for i in range(4):
        a = 0.03 + 0.57 * i
        r.fill("#386282", r.box(a, 0.36, a + 0.52, 0.86))
        r.raised(a, 0.36, a + 0.52, 0.86, 0.03)
        r.fill("#8d969b", r.box(a + 0.04, 0, a + 0.08, 0.36) + r.box(a + 0.44, 0, a + 0.48, 0.36))
    k["chairs"] = r
    r = b.piece(1.9, 0.9, 34, name="couch")
    r.fill("#d9dcd8")
    r.fill("#2e7d78", r.box(0, 0.68, 1.9, 0.9))
    r.light(r.box(0, 0.85, 1.9, 0.89), "#ffffff", 0.3)
    for i in range(3):
        r.raised(0.04 + 0.61 * i, 0.08, 0.62 + 0.61 * i, 0.62, 0.02)
        r.fill("#8d969b", r.box(0.26 + 0.61 * i, 0.52, 0.42 + 0.61 * i, 0.55))
    k["couch"] = r
    r = b.piece(0.9, 1.95, 34, name="couch top")
    r.fill("#3a928b")
    r.raised(0.02, 0.02, 0.88, 1.93, 0.04)
    r.fill("#efede6", r.box(0.18, 0, 0.72, 1.95))                                # the paper down the middle
    r.shade(r.box(0.18, 0, 0.72, 1.95) * r.noise(0.15, 0.4), "#8a9a9a", 0.35)
    r.fill("#dfe8ea", r.box(0.10, 1.42, 0.80, 1.86))
    r.raised(0.10, 1.42, 0.80, 1.86, 0.05)
    k["bed"] = r
    r = b.piece(1.7, 2.1, 34, name="cupboards")                                   # below a worktop, above it glass doors and jars
    r.fill("#eceae2")
    r.fill("#8f6b47", r.box(0, 0, 1.7, 0.88))
    for i in range(3):
        r.raised(0.03 + 0.55 * i, 0.08, 0.55 + 0.55 * i, 0.8, 0.025)
    r.fill("#5c666e", r.box(0, 0.88, 1.7, 0.95))
    cv.shelves(r, 0.05, 1.3, 1.65, 2.05, 2, lambda q, a, c, y, h, i: cv.tin_row(q, a, c, y, 9 + i, h * 0.8), back="#cfd8d6", wood="#e5e8ea")
    r.light(r.box(0.05, 1.3, 1.65, 2.05), "#d6eef2", 0.25)
    r.fill("#5c666e", r.box(0.83, 1.3, 0.87, 2.05))
    k["cupboard"] = r
    for key, ts in (("post_a", (("WASH", "#2e7d78"), ("YOUR", "#2e7d78"), ("HANDS", "#2e7d78"))), ("post_b", (("NOW", "#b8352f"), ("THE OTHER", "#b8352f"), ("HAND", "#b8352f"))), ("chart", (("E", "#26221f"), ("F P", "#26221f"), ("T O Z", "#26221f"), ("L P E D", "#26221f")))):
        r = b.piece(0.7, 0.95, 48, name={"post_a": "poster", "post_b": "other poster", "chart": "eye chart"}[key])
        r.fill("#f5f1e4")
        r.fill(ts[0][1], np.maximum(1 - r.box(0.02, 0.02, 0.68, 0.93), 0))
        for i, (t, c) in enumerate(ts):
            h = (0.24, 0.17, 0.11, 0.07)[i] if key == "chart" else 0.13
            r.letters(t, 0.35, (0.66, 0.44, 0.27, 0.14)[i] if key == "chart" else 0.68 - 0.22 * i, h if len(t) < 7 else 0.085, c, thick=0.22, thin=0.17, gap=0.2, serif=False)
        k[key] = r

    b.doors = {}
    for key, c, n, g in (("trauma", "#2e546e", "ambulance door", True), ("rear", "#5c666e", "staff door", False), ("room", "#8f6b47", "room door", True)):
        r = b.piece(1.0, 2.35, 36, name=n)
        cv.panel_door(r, c, glass=g)
        b.doors[key] = r
    b.plains(PLAIN)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "pale", "blue", "steel"
    return k


def build():
    oc.reset()
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1994), [(X0 + 0.1, XE + 0.05, 0.0, CEIL + 0.02, Z0 + 0.1, Z1 - 0.1), (XE - 0.05, X1 - 0.1, 0.0, CEIL + 0.02, Z0 + 0.1, EZ - 0.1)], px=40)
    k = paint(b)
    m = b.m
    fz, ez, bz, wx, ex = Z1 - T / 2, EZ - T / 2, Z0 + T / 2, X0 + T / 2, X1 - T / 2

    # --- the ground ---
    b.pad(X0, XE, Z0, Z1, "floor")
    b.pad(XE, X1, Z0, EZ, "floor")
    b.skirt(X0, XE, Z0, Z1, "base", sides="nsw", out=0.03)
    b.skirt(XE, X1, Z0, EZ, "base", sides="nse", out=0.03)
    b.pad(-9.1, XE, Z1, Z1 + 2.7, "paving", edge="paving")
    b.pad(XE, 12.7, EZ, Z1 + 2.7, "paving", edge="paving")
    b.pad(-6.25, 10.25, Z0 - 2.3, Z0, "paving", edge="paving")
    b.pad(-14.5, X0, -7.6, 6.0, "asphalt", edge="asphalt")
    for z in (-3.6, 2.0):
        b.rect("u", -14.2, -9.3, z - 0.06, z + 0.06, 0.05, "hazard")

    # --- the walls, each one: brick, then its two blue courses ---
    def wall(along, at, a, c, out, gaps, top, glazed=(), line=True):
        if line:
            old.wall(b, along, at, a, c, CEIL, "brick", gaps, line="lined", out=out, glazed=glazed, t=T)
        b.wall(along, at, a, c, CEIL if line else ROOF, top, out, "band", "brick", t=T, cap="blue", base=top - 1.0)
    main, w = (2.4, 1.7, 0.0, 2.42), (-4.2, 6.2, 0.85, 3.15, k["wait"], None)
    wall("x", fz, X0, XE, 1, [main, w], PAR)
    for a in (-7.3, -4.2):
        b.show("n", a, a + 3.1, 0.82, 3.2, Z1 - T - 0.03, k["in"])
    g = [(8.2, 1.05, 1.25, 2.95), (10.8, 1.05, 1.25, 2.95)]
    wall("x", ez, XE, X1, 1, g, TALL, g)
    b.wall("z", XE + T / 2, Z1, EZ, 0.0, CEIL, -1, "brick", "lined", t=T, base=0.0, line_base=0.04)
    b.rect("n", XE, XE + T, 0.04, CEIL, Z1, "lined", base=0.04)
    b.wall("z", XE + T / 2, Z1, EZ, CEIL, TALL, -1, "band", "brick", t=T, cap="blue", base=TALL - 1.0)
    b.wall("z", XE + T / 2, Z0, Z1, ROOF, TALL, -1, "band", "brick", t=T, cap="blue", base=TALL - 1.0)
    port = (-0.8, 2.1, 0.0, 2.45)
    g = [(4.4, 1.6, 1.15, 2.85), (-5.2, 1.4, 1.25, 2.85)]
    wall("z", wx, Z0, Z1, -1, [port] + g, PAR, g)
    g = [(z, 1.1, 1.25, 2.95) for z in (4.2, 0.0, -4.2)]
    wall("z", ex, Z0, EZ, 1, g, TALL, g)
    rear, g = (2.4, 1.3, 0.0, 2.35), [(-4.5, 1.4, 1.3, 2.85)]
    wall("x", bz, X0, XE, -1, [rear] + g, PAR, g)
    g = [(8.6, 1.2, 1.3, 2.85)]
    wall("x", bz, XE, X1, -1, g, TALL, g)
    b.floor(X0 + T, XE + T, Z0 + T, Z1 - T, ROOF, "roof", thick=ROOF - CEIL, under="plaster")
    b.floor(XE + T, X1 - T, Z0 + T, EZ - T, ROOF + 0.4, "roof", thick=ROOF + 0.4 - CEIL, under="plaster")
    b.block((-3.2, ROOF + 0.48, -2.5), (2.4, 0.96, 1.8), "steel", solid=True)
    b.block((9.2, ROOF + 0.82, -2.8), (1.8, 0.85, 1.5), "steel", solid=True)

    # --- the front: the hedge, the canopy, the plaque, the cross ---
    b.block((-4.2, 0.28, Z1 + 0.45), (6.3, 0.56, 0.86), "base", solid=True, sides="sew")
    hedge = {s: k["hedge"].uv(0, 0, 6.0, 0.3) for s in "s"}
    hedge.update({"u": k["hedge"].uv(0, 0.3, 6.0, 0.95), "e": k["hedge"].uv(0, 0, 0.7, 0.3), "w": k["hedge"].uv(1, 0, 1.7, 0.3)})
    b.rect("u", -7.35, -1.05, Z1 + 0.02, Z1 + 0.88, 0.56, "soil")
    b.block((-4.2, 0.7, Z1 + 0.45), (6.0, 0.3, 0.68), "soil", pics=hedge, sides="sewu")
    b.block((-4.2, 3.34, Z1 + 0.36), (6.5, 0.12, 0.72), "blue", sides="sewud")
    b.block((2.6, 3.46, Z1 + 1.32), (5.0, 0.42, 2.64), "blue", solid=True, sides="ewud", pics={})
    b.show("s", 0.1, 5.1, 3.25, 3.67, Z1 + 2.64, k["sign"])
    b.rect("u", 0.1, 5.1, Z1 + 0.02, Z1 + 2.62, 3.69, "seam")
    for x in (0.4, 4.8):
        b.post(x, Z1 + 2.42, 0.04, 3.25, 0.24, "dark")
    b.rect("d", 1.9, 3.3, Z1 + 0.85, Z1 + 1.75, 3.23, "lamp")
    b.casing("x", fz, main, 1, "dark", t=T)
    for x in (1.2, 3.6):
        b.show("s", x - 0.38, x + 0.38, 0.04, 2.44, Z1 + 0.05, k["slide"])
    b.show("s", 4.12, 4.98, 1.2, 1.82, Z1 + 0.04, k["plaque"])
    b.block((9.5, 4.0, EZ + 0.05), (1.3, 1.3, 0.1), "pale", pics={"s": k["cross"]}, sides="nsewud")

    # --- the side: where the ambulances back in ---
    old.door(b, "z", wx, -1, port, m, leaves=2, leaf="trauma", t=T)
    b.block((-11.65, 3.98, -0.8), (5.3, 0.42, 8.2), "blue", solid=True, sides="nswd")
    b.rect("u", -14.3, X0, -4.9, 3.3, 4.2, "seam")
    b.show("w", -3.2, 1.6, 3.77, 4.19, -14.34, k["amb"])
    b.block((X0 - 0.06, 2.8, -0.8), (0.12, 0.22, 0.56), "red", sides="nswud")
    b.rect("d", -12.3, -10.7, -2.4, 0.8, 3.75, "lamp")
    for z, s in ((-4.3, 1), (2.7, -1)):
        b.post(-13.85, z, 0.0, 3.77, 0.3, "dark")
        b.block((-13.85, 0.55, z + s * 0.65), (0.18, 1.1, 0.18), "hazard", solid=True, sides="nsewu")

    # --- the back: a staff door, the oxygen in its pen ---
    old.door(b, "x", bz, -1, rear, m, leaf="rear", t=T)
    b.block((2.4, 2.55, Z0 - 0.52), (1.9, 0.12, 1.05), "blue", solid=True, sides="newud")
    b.turned(-1.6, Z0 - 1.15, [(0.04, 0.52), (2.45, 0.52), (2.75, 0.15)], ("white", "white"), n=10, solid=0.55)
    for x in (-2.75, -0.45):
        b.block((x, 0.87, Z0 - 1.15), (0.08, 1.66, 2.1), "steel", solid=True)
    b.block((-1.6, 0.87, Z0 - 2.18), (2.38, 1.66, 0.08), "steel", solid=True)

    # --- the rooms ---
    part = lambda along, at, a, c, gaps=(): old.wall(b, along, at, a, c, CEIL, "lined", [(u, w, 0.0, h) for u, w, h in gaps], t=0.18, line="lined", base=0.04)
    part("x", -2.2, X0 + T, X1 - T, ((-5.2, 1.35, 2.28), (2.4, 1.6, 2.32), (8.8, 1.25, 2.28)))
    part("z", -1.2, Z0 + T, -2.29)
    part("z", 5.6, Z0 + T, -2.29)
    part("z", XE, 0.5, Z1, ((2.8, 1.25, 2.28),))
    b.block((XE, CEIL / 2, 0.47), (0.18, CEIL, 0.06), "plaster", sides="n")
    for z in (3.0, 5.2):                                                         # the chairs, back to back in fours
        for a in (-6.7, -4.4):
            b.show("s", a, a + 2.3, 0.04, 0.9, z + 0.31, k["chairs"])
            b.show("n", a, a + 2.3, 0.04, 0.9, z - 0.31, k["chairs"])
        b.block((-4.4, 0.47, z), (4.6, 0.86, 0.62), "chair", solid=True, sides="ewu")
    b.block((3.2, 0.58, 1.2), (3.4, 1.08, 0.78), "wood", solid=True, pics={"s": k["desk"], "n": k["desk"].uv(0, 0, 0.9, 1.08)}, sides="nsewu")
    b.block((2.4, 1.28, 1.1), (0.45, 0.34, 0.35), "steel", sides="nsewu")
    for x, z, s in ((-5.6, -5.4, 1), (9.2, -5.4, 1), (9.6, 5.2, 1)):
        b.block((x, 0.48, z), (0.86, 0.88, 1.95), "couch", solid=True, pics={"e": k["couch"], "w": k["couch"], "u": k["bed"]}, sides="nsewu")
        b.block((x + 1.85, 0.5, z), (0.62, 0.92, 1.6), "wood", solid=True, pics={"w": k["cupboard"].uv(0, 0, 1.7, 0.95), "e": k["cupboard"].uv(0, 0, 1.7, 0.95)}, sides="nsewu")
    for way, a, y, at, pic in (("s", -8.0, 1.6, -2.09, "post_a"), ("s", -3.2, 1.6, -2.09, "post_b"), ("s", 4.4, 1.6, -2.09, "post_a"), ("s", 6.6, 1.6, -2.09, "chart"), ("n", -7.6, 1.6, -2.31, "chart"), ("n", 10.4, 1.6, -2.31, "post_b"), ("e", 5.0, 1.6, XE + 0.11, "chart"), ("w", 4.6, 1.6, XE - 0.11, "post_b")):
        b.show(way, a, a + 0.7, y, y + 0.95, at, k[pic])
    for x in (-5.0, 1.5, 9.4):
        for z in (-4.9, -0.8, 4.4):
            b.block((x, CEIL - 0.05, z), (1.3, 0.09, 0.55), "lamp", sides="nsewd")

    notes = ("The east side's clinic, 1994: 27 x 20.4 m with its ambulance bay and paving, parapets at 5 and 5.5 m. A step-free door "
             "1.7 x 2.4 m under a canopy, a double door 2.1 m wide under a bay 3.77 m high for ambulances, a staff door behind. A "
             "waiting room, a desk, a corridor, three rooms with couches. One image, 1024 across, painted by the script; the brick is "
             "the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(X0, XE, 0, PAR, Z0, Z1, "nsw", proud=0.3)
        f.poly([(X0, ROOF + 0.35, Z1), (XE, ROOF + 0.35, Z1), (XE, ROOF + 0.35, Z0), (X0, ROOF + 0.35, Z0)], (0, 1, 0), proud=0.5, deep=0.8)
        f.box(XE, X1, 0, TALL, Z0, EZ, "nsew", proud=0.3)
        f.poly([(XE, TALL - 0.25, EZ), (X1, TALL - 0.25, EZ), (X1, TALL - 0.25, Z0), (XE, TALL - 0.25, Z0)], (0, 1, 0), proud=0.5, deep=0.8)
        f.box(0.1, 5.1, 3.25, 3.68, Z1, Z1 + 2.64, "sewud", proud=0.2, deep=0.3)
        f.box(-14.3, X0, 3.77, 4.2, -4.9, 3.3, "nswud", proud=0.2, deep=0.3)
        f.box(-7.35, -1.05, 0, 0.85, Z1, Z1 + 0.88, "sewu", proud=0.2, deep=0.3)
        f.box(-2.8, -0.4, 0, 1.7, Z0 - 2.2, Z0, "new", proud=0.2, deep=0.3)
        for x, z in ((0.4, Z1 + 2.42), (4.8, Z1 + 2.42), (-13.85, -4.3), (-13.85, 2.7)):
            h = 3.25 if x > 0 else 3.77
            f.poly([(x - 0.15, 0, z), (x + 0.15, 0, z), (x + 0.15, h, z), (x - 0.15, h, z)], (0, 0, 1), proud=0.3, deep=0.3)
            f.poly([(x, 0, z - 0.15), (x, 0, z + 0.15), (x, h, z + 0.15), (x, h, z - 0.15)], (-1, 0, 0), proud=0.3, deep=0.3)
    b.finish(notes, tints={"wall": "#c9bc9f"}, shots=(("front", 326, 14, 1.05), ("back", 146, 16, 1.05)), middle=(-0.8, 2.5, 0.0), far=far,
             eyes=((-1.0, 1.7, 17.0, 0), (9.0, 1.7, 16.0, 0), (-19.0, 1.7, 1.5, 80), (2.4, 1.7, 6.8, 40), (-7.8, 1.7, -0.8, 90), (-3.0, 1.7, -7.2, 220), (7.2, 1.7, 7.4, 220), (1.0, 1.7, -14.0, 180)))


if __name__ == "__main__":
    build()
