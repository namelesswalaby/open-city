"""Oxgate north side: the Mill Street church hall (`oxgate_mill_church_hall`).

The parish's hall, 1926: brick to the sills, stucco and dark timber over it, under one big
shingle roof with its front gable clipped. The west slope runs on down over a low aisle, so
the ridge is well off the middle. The door on Mill Street is in a timber porch left of the
big window. Inside: a lobby, the hall open to its trusses, a stage, the kitchen with a
hatch. The co-op rents it on weekdays and gives out the vegetable boxes from the long
table; its beds, the hand cart and the picnic tables are in the side yard on the east.

The outline, the porch, the trusses and what a body bumps into are shapes. Brick, timbering, shingle, sashes, the stage set and
lettering are paint, in one image made here.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (30 x 38 m).

    python3 art/build.py oxgate_mill_church_hall
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_game import bl
from oc_painter import ramp
from oc_painter_civic import Civic, inner_window, old, outer_window
from oxgate_shapes import T, door, footing, loft, pad, rail, sheet, wall  # noqa: F401 (the fair's barns, its grandstand and the south church take these from here)

NAME = "oxgate_mill_church_hall"
W, E, N, S = -9.0, 3.0, -15.0, 13.0          # the hall
AW = -11.6                                   # the low aisle's west wall
RX, RY, PITCH = -3.0, 8.5, 0.64              # the ridge: where, how high, how steep
CLIP = 6.9                                   # the front gable is cut off at this height
KE, KN, KS = 10.0, -13.0, -3.6               # the kitchen wing
SILL = 1.3
SZ = -10.4                                   # the stage's edge

PLAIN = {
    "timber": "#46352a", "stone": "#bdb29b", "frame": "#6e2f2a", "door": "#6e2f2a", "plaster": "#e6ddc6", "tile": "#b7b9ae", "steel": "#aab0b2", "iron": "#2a2d30", "wood": "#8a6440",
    "chair": "#4f6f5c", "curtain": "#7d2733", "crate": "#c39a5f", "greens": "#5f8a3a", "greens_b": "#7f9f45", "earth": "#4b3a2b", "bell": "#9a7b3a", "bin": "#35543f", "lamp": "#f6e7b0",
    "line": "#e8e2cf", "reveal": "#b8a987",
}


def roof_y(x):
    return RY - PITCH * abs(x - RX)


def veg(r, x0, y0, x1, y1):
    """A crate, seen from over it: leaves, roots, something red."""
    r.fill("#8a6a3e", r.box(x0, y0, x1, y1))
    r.fill("#2f2a1c", r.box(x0 + 0.03, y0 + 0.03, x1 - 0.03, y1 - 0.03))
    tone = (("#5f8a3a", "#7f9f45", "#4a7030"), ("#c4702f", "#d98a3c", "#a85a24"), ("#7d2733", "#a03a3a", "#5f8a3a"), ("#cfd6b4", "#5f8a3a", "#e6e2c8"))[int(r.rng.integers(4))]
    for _ in range(16):
        r.fill(tone[int(r.rng.integers(3))], r.oval(r.rng.uniform(x0 + 0.08, x1 - 0.08), r.rng.uniform(y0 + 0.08, y1 - 0.08), 0.07, 0.06))


def paint(b):
    k = {}

    def lining(r):                                                              # stained boards to the elbow, distemper over
        cv.lined(r, "#80573a", "#e6ddc6", 1.25, matchboard=True, rail="#4a3226", top=None, skirting="#3a281e")

    def maple(r):
        cv.boards(r, "#b98a55", 0.10, vary=0.04)

    def planks(r):                                                              # the roof's underside: boards, a rafter now and then
        cv.boards(r, "#a5784c", 0.16)
        r.shade(((r.X / (r.mw / 48)) % 1.0 < 0.13), "#2a1c12", 0.6)
    cv.strips(b, 34, {
        "stucco": (3.2, 30, lambda r: (op.plaster(r, "wall"), r.mottle(0.05, 0.05, 0.07), cv.runs(r, 26, r.mh, (0.5, 2.4), "#8c857c", 0.3)), "wall", "zero"),
        "brick": (2.7, 30, lambda r: (op.brick(r, "#8c5b41"), r.shade(1 - ramp(r.Y, 0.0, 0.5), op.SOOT, 0.4)), "painted", "zero"),
        "lined": (3.0, 28, lining), "floor": (1.2, 30, maple), "stage": (1.2, 26, lambda r: cv.boards(r, "#7c5636", 0.18)), "boards": (2.0, 26, planks),
        "shingle": (2.0, 30, lambda r: op.shingles(r, "#5a6650")), "tiles": (1.6, 28, lambda r: cv.tiles(r, "#b7b9ae", "#a3a69a", 0.4)),
        "paving": (1.6, 28, lambda r: cv.ground(r, "#9a958a", joint=1.6))})

    b.paints["boards"].slide = 0.0                                               # the rafters run from eave to ridge
    ox, tb = "#6e2f2a", "#54402f"
    b.windows = {}
    for (w, h), c, r_, q in (((4.4, 2.8), 5, 3, dict(glow=0.3)), ((1.9, 2.6), 2, 3, dict(seed=1.0)), ((1.2, 1.6), 2, 2, dict(seed=2.0)),
                                   ((2.0, 1.08), 3, 1, dict(seed=3.0)), ((1.2, 1.0), 2, 1, dict(seed=4.0))):
        b.windows[(w, h)] = (outer_window(b, w, h, c, r_, ox, tb, blinds=(), meet=None, joints=0, sides=0.10, sill=0.12, head=0.20, px=38 if w < 4 else 34, **q),
                             inner_window(b, w, h, c, r_, frame="#8a6440", wall="#e6ddc6", px=26, meet=None, seed=q.get("seed", 0.0)))
    b.doors = {}
    r = b.piece(1.0, 2.35, 38, name="front door")
    cv.panel_door(r, ox)
    b.doors["door"] = r
    r = b.piece(1.0, 2.2, 34, name="back door")
    cv.boards(r, "#5a3a2c", 0.14, upright=True)
    r.raised(0, 0, 1.0, 2.2, 0.04)
    for y in (0.3, 1.9):
        r.fill("#2a2d30", r.box(0, y, 0.7, y + 0.07))
    b.doors["plank"] = r
    r = b.piece(2.4, 0.44, 48, name="hall name")
    cv.signboard(r, "PARISH HALL", "#46352a", "#e2c88a", edge="#e2c88a")
    k["name"] = r
    r = b.piece(1.9, 1.1, 44, name="street board")
    r.fill("#e8dfc8")
    r.raised(0, 0, 1.9, 1.1, 0.04)
    for y, t, s, c in ((0.80, "SATURDAY", 0.13, "#7d2733"), (0.57, "VEGETABLES  9", 0.11, "#2a2420"), (0.37, "BINGO  7", 0.11, "#2a2420"), (0.17, "THE MILL: A TRAGEDY", 0.09, "#2a2420")):
        r.letters(t, 0.95, y, s, c, thick=0.2, thin=0.14, gap=0.3, serif=False)
    k["board"] = r

    r = b.piece(8.6, 3.4, 40, name="stage scenery")                                # painted by the parish, forty years ago
    r.fill("#8fb3bd")
    r.fill("#e4d9b8", 1 - ramp(r.Y, 0.8, 2.6), 0.6)
    for x, y, w in ((1.6, 2.7, 0.7), (3.0, 2.95, 0.5), (6.9, 2.6, 0.9)):
        for d in (-0.4, 0, 0.45):
            r.fill("#efe8d6", r.oval(x + d * w, y + 0.08 * (d == 0), w * 0.45, 0.17, 0.4), 0.85)
    r.fill("#8a9a6a", r.Y < 1.25 + 0.35 * np.sin(r.X * 0.9 + 0.4))
    r.fill("#6d8a4a", r.Y < 0.85 + 0.25 * np.sin(r.X * 1.3 + 2.0))
    r.fill("#54733c", r.Y < 0.35 + 0.12 * np.sin(r.X * 2.1))
    r.fill("#5d8a9c", r.poly([(2.4, 0), (4.4, 0), (4.7, 0.95), (4.5, 0.95)]))
    r.fill("#c9b48c", r.box(5.2, 0.5, 6.6, 2.3))                                    # a mill, no door in it
    r.shade(r.box(6.1, 0.5, 6.6, 2.3), op.STAIN, 0.5)
    r.fill("#7d2733", r.poly([(5.0, 2.3), (6.8, 2.3), (5.9, 3.1)]))
    for x in (5.45, 6.05):
        r.fill("#3a2f2a", r.box(x, 1.5, x + 0.3, 1.9))
    r.fill("#5a4030", np.clip(r.oval(5.1, 0.85, 0.62, 0.62) - r.oval(5.1, 0.85, 0.48, 0.48), 0, 1))
    for i in range(4):
        a = math.pi * i / 4 + 0.2
        r.fill("#5a4030", r.line(5.1 - 0.58 * math.cos(a), 0.85 - 0.58 * math.sin(a), 5.1 + 0.58 * math.cos(a), 0.85 + 0.58 * math.sin(a), 0.07))
    r.mottle(0.9, 0.7, 0.08)
    r.shade(r.box(4.27, 0, 4.31, 3.4), op.STAIN, 0.6)
    k["scenery"] = r
    r = b.piece(1.2, 3.2, 30, name="stage curtain")
    r.fill("#7d2733")
    f = np.sin(r.X * 2 * math.pi / 0.2 + 0.6 * np.sin(r.Y * 1.1))
    r.shade(np.clip(-f, 0, 1), "#1a0a10", 0.6)
    r.light(np.clip(f - 0.3, 0, 1), "#e8806a", 0.25)
    r.shade(1 - ramp(r.Y, 0, 0.5), op.SOOT, 0.4)
    k["curtain"] = r
    r = b.piece(2.4, 0.6, 32, name="vegetable boxes")
    for i in range(4):
        veg(r, 0.6 * i + 0.02, 0.0, 0.6 * i + 0.56, 0.6)
    k["veg"] = r
    r = b.piece(2.4, 0.3, 30, name="box sides")
    r.fill("#2f261a")
    for i in range(4):
        r.fill("#c39a5f", r.box(0.6 * i + 0.02, 0, 0.6 * i + 0.56, 0.3))
        r.shade(r.box(0.6 * i + 0.02, 0.13, 0.6 * i + 0.56, 0.16), op.NIGHT, 0.6)
        r.fill("#54733c", r.box(0.6 * i + 0.2, 0.05, 0.6 * i + 0.4, 0.1), 0.6)
    k["boxes"] = r
    r = b.piece(2.0, 1.5, 28, name="coats")
    cv.coats(r, "#e6ddc6", full=0.8, rail="#4a3226")
    k["coats"] = r
    r = b.piece(2.0, 1.9, 30, name="plate rack")
    cv.shelves(r, 0, 0, 2.0, 1.9, 4, lambda q, a, c, y, h, i: [q.fill("#efeade", q.oval(a + 0.12 + 0.17 * j, y + 0.15, 0.10, 0.14)) or q.shade(q.oval(a + 0.12 + 0.17 * j, y + 0.15, 0.06, 0.09), op.STAIN, 0.3) for j in range(11)], back="#6b4c34")
    k["plates"] = r
    r = b.piece(2.6, 0.9, 32, name="range")
    r.fill("#a3a9aa")
    for i in range(3):
        r.fill("#2a2d30", r.box(0.08 + 0.85 * i, 0.14, 0.80 + 0.85 * i, 0.58))
        r.fill("#d5dad8", r.box(0.12 + 0.85 * i, 0.60, 0.76 + 0.85 * i, 0.63))
        for j in range(4):
            r.fill("#2a2d30", r.oval(0.16 + 0.85 * i + 0.17 * j, 0.76, 0.045, 0.045))
    k["range"] = r
    r = b.piece(5.2, 0.9, 26, name="kitchen cupboards")
    r.fill("#8fa08a")
    for i in range(8):
        r.raised(0.04 + 0.65 * i, 0.12, 0.62 + 0.65 * i, 0.84, 0.03)
        r.fill("#2a2d30", r.oval(0.55 + 0.65 * i, 0.55, 0.025, 0.04))
    r.shade(r.box(0, 0, 5.2, 0.1), op.NIGHT, 0.7)
    k["cupboards"] = r
    r = b.piece(1.5, 1.2, 34, name="piano")
    r.fill("#46352a")
    r.raised(0.05, 0.75, 1.45, 1.15, 0.03)
    r.raised(0.05, 0.08, 1.45, 0.52, 0.03)
    r.fill("#efe8d6", r.box(0.1, 0.58, 1.4, 0.68))
    r.fill("#1c1814", r.box(0.1, 0.62, 1.4, 0.68) * ((r.X / 0.065) % 1.0 < 0.5) * ((r.X / 0.455) % 1.0 < 0.8))
    r.fill("#efe8d6", r.box(0.55, 0.80, 0.95, 1.05))
    k["piano"] = r
    r = b.piece(1.0, 0.9, 32, name="notice board")
    cv.pinned(r, "#a8743e", n=5)
    k["pinned"] = r
    r = b.piece(1.4, 0.9, 28, name="stacked chairs")
    cv.crate(r, "#4f6f5c", 7, line=op.NIGHT)
    k["stack"] = r
    r = b.piece(3.4, 1.4, 26, name="vegetable bed")
    r.fill("#4b3a2b")
    r.mottle(0.08, 0.08, 0.25)
    for y in (0.35, 0.72, 1.08):
        for x in np.arange(0.18, 3.35, 0.24):
            r.fill(("#5f8a3a", "#7f9f45", "#4a7030")[int(r.rng.integers(3))], r.oval(x, y, r.rng.uniform(0.07, 0.13), 0.11))
    k["bed"] = r
    r = b.piece(0.84, 0.84, 32, name="cart wheel")
    cv.wheel_face(r, land="#7a5a38")
    k["wheel"] = r
    b.name_all(k)
    b.plains(PLAIN)
    b.desks = cv.Desks(b, "#8a6440", "#4f6f5c", "#2a2d30", px=34)
    b.tables = cv.tables(b, "#8a6440", "#3a2f26", px=24)
    b.levels, b.casing_role, b.edge_role, b.string = [0.04], "timber", "timber", "wood"
    return k


def build():
    oc.reset()

    def hall(x, y, z):
        return AW + 0.1 < x < E - 0.1 and N + 0.1 < z < S - 0.1 and 0 <= y < roof_y(x) - 0.12

    def kitchen(x, y, z):
        return E - 0.1 < x < KE - 0.1 and KN + 0.1 < z < KS - 0.1 and 0 <= y < 2.62
    b = Civic(NAME, cv.Sheet(1024, 1600, seed=1926), [hall, kitchen], px=38)
    k = paint(b)
    m = b.m
    half = (RY - CLIP) / PITCH               # half the clipped edge

    # --- the ground ---
    old.pad(b, AW, E, N, S, "floor")
    old.pad(b, E, KE, KN, KS, "tiles")
    b.skirt(AW, E, N, S, "brick")
    b.skirt(E, KE, KN, KS, "brick", sides="nse")
    b.pad(-8.4, -4.0, S, 19.0, "paving", edge="stone")           # the walk in from Mill Street
    b.pad(E + 0.1, 12.6, KS, 1.6, "paving", edge="stone")        # the yard by the kitchen door
    b.pad(5.2, 7.2, 1.6, 19.0, "paving", edge="stone")           # the yard's own way in, for the cart
    b.pad(-4.0, 4.6, 16.6, 17.8, "paving", edge="stone")
    b.pad(-7.0, 9.0, -17.6, -16.2, "paving", edge="stone")       # behind

    # --- the walls: brick to the sill, stucco over ---
    top_f = [(AW, roof_y(AW) - 0.2), (RX - half, CLIP - 0.2), (RX + half, CLIP - 0.2), (E, roof_y(E) - 0.2)]
    top_b = [(AW, roof_y(AW) - 0.2), (RX, RY - 0.2), (E, roof_y(E) - 0.2)]
    front = [(-6.2, 1.8, 0.0, 2.5), (-0.6, 4.4, SILL, 4.1), (-10.4, 0.7, 1.4, 2.2)]
    attic = [(-3.4, 1.5, 5.0, 6.1)]
    fz, bz = S - T / 2, N + T / 2

    def two(along, at, a, c, top, gaps, out):
        """Brick to the sill and stucco over it, the openings through both."""
        glass = [g for g in gaps if g[2] > 0.1 and g != HATCH]
        low = [g for g in gaps if g not in glass]
        old.wall(b, along, at, a, c, SILL, "brick", low, line="lined", out=out)
        old.wall(b, along, at, a, c, top, "stucco", [(u, w, max(s, SILL), h) for u, w, s, h in low] + glass, bottom=SILL, line="lined", out=out, glazed=glass)
    HATCH = (-8.3, 2.6, 1.05, 2.2)
    two("x", fz, AW, E, top_f, front + attic, 1)
    back = [(-10.3, 1.1, 0.0, 2.2), (-5.4, 1.2, 2.6, 4.2), (0.6, 1.2, 2.6, 4.2)]
    two("x", bz, AW, E, top_b, back, -1)
    old.door(b, "x", bz, -1, back[0], m, leaf="plank", shut=True)
    # the east side: the kitchen's door and hatch, then three tall windows on the yard
    ex = E - T / 2
    two("z", ex, N, S, roof_y(E) - 0.2, [(-4.7, 1.1, 0.0, 2.2), HATCH, (-0.9, 1.9, SILL + 0.001, 3.9), (3.2, 1.9, SILL + 0.001, 3.9), (8.4, 2.6, SILL + 0.001, 3.9)], 1)
    b.block((ex - 0.05, 1.02, -8.3), (0.6, 0.06, 2.8), "wood", solid=True, sides="nsewud")      # the hatch's shelf
    # the west side: the low aisle's wall, four small windows where they were wanted
    two("z", AW + T / 2, N, S, roof_y(AW) - 0.2, [(-11.6, 0.9, 1.4, 2.3), (-4.52, 1.8, 1.4, 2.4), (-0.6, 1.8, 1.4, 2.4), (3.0, 1.2, 1.4, 2.4)], -1)
    # the timber is flat to the wall: a rail at the sill, posts between the windows, studs in the front gable
    zt = S + 0.025
    b.rect("s", -8.6, 2.75, 4.32, 4.52, zt + 0.004, "timber")
    for u, y0, y1 in ((-8.6, SILL, 4.34), (-3.25, SILL, 4.34), (2.2, SILL, 4.34), (-7.2, 4.52, 5.55), (-5.7, 4.52, 6.5), (-4.45, 4.52, 6.6), (-2.3, 4.52, 6.6), (-0.9, 4.52, 6.6), (0.7, 4.52, 5.9)):
        b.rect("s", u - 0.1, u + 0.1, y0, y1, zt, "timber")
    for (xa, ya), (xb, yb) in (((-7.1, 4.55), (-5.8, 6.2)), ((-0.8, 6.3), (0.6, 4.55))):
        b.poly([(xa - 0.1, ya, zt + 0.008), (xa + 0.1, ya, zt + 0.008), (xb + 0.1, yb, zt + 0.008), (xb - 0.1, yb, zt + 0.008)], "timber", look=(0, 0, 1))
    for z in (-14.6, -2.6, 1.15, 5.6, 10.7, 12.7):
        b.rect("e", z - 0.1, z + 0.1, SILL, 4.4, E + 0.025, "timber")
    for a, c, at, w in ((N, S, E + 0.03, "e"), (N, S, AW - 0.03, "w"), (AW, -7.2, S + 0.03, "s"), (-5.2, E, S + 0.03, "s"), (AW, E, N - 0.03, "n")):
        for p, q in ((a, min(c, -5.35)), (-4.05, c)) if w == "e" else ((a, c),) if w != "n" else ((a, -10.95), (-9.65, c)):
            b.rect(w, p, q, SILL - 0.06, SILL + 0.06, at, "timber")
    for z in (-13.4, -8.0, -2.6, 1.5, 6.0, 11.0):
        b.block((AW - 0.14, 0.95, z), (0.3, 1.9, 0.5), "brick", solid=True)         # buttresses on the low side

    # --- the roof ---
    ze, zb = S + 0.7, N - 0.5
    xe, xw = E + 0.65, AW - 0.55
    rz = ze - 2.1                            # where the ridge ends, behind the clipped gable
    b.slope([(xe, roof_y(xe), ze), (xe, roof_y(xe), zb), (RX, RY, zb), (RX, RY, rz), (RX + half, CLIP, ze)], "shingle", under="boards", edge="timber", thick=0.24, edges=(0, 1, 4))
    b.slope([(xw, roof_y(xw), zb), (xw, roof_y(xw), ze), (RX - half, CLIP, ze), (RX, RY, rz), (RX, RY, zb)], "shingle", under="boards", edge="timber", thick=0.24, edges=(0, 1, 4))
    b.slope([(RX - half, CLIP, ze), (RX + half, CLIP, ze), (RX, RY, rz)], "shingle", under="boards", edge="timber", thick=0.24, edges=(0,))
    b.block((-7.2, 6.9, -6.0), (0.9, 3.0, 0.8), "brick", sides="nsew")              # the furnace chimney
    b.block((-7.2, 8.45, -6.0), (1.1, 0.14, 1.0), "stone", sides="nsewud")
    b.block((RX, RY + 0.35, 1.5), (0.9, 0.7, 1.3), "timber", sides="nsew")          # a ridge vent
    b.gable((RX, RY + 0.7, 1.5), (1.4, 1.7), 0.45, m["shingle"], ridge="z", solid=False)

    # --- the porch on Mill Street ---
    px0, px1, pz = -8.3, -4.1, 16.2
    for x, z in ((px0 + 0.2, pz - 0.25), (px1 - 0.2, pz - 0.25)):
        b.block((x, 0.45, z), (0.6, 0.9, 0.6), "brick", solid=True, sides="nsew")
        b.block((x, 0.93, z), (0.7, 0.08, 0.7), "stone")
        b.block((x, 1.76, z), (0.24, 1.6, 0.24), "timber", sides="nsew")
        b.hit((x, 1.75, z), (0.24, 1.6, 0.24))
    b.block((px0 + 0.2, 0.45, 14.5), (0.35, 0.9, 2.6), "brick", solid=True)         # a low wall on the weather side only
    b.block((px0 + 0.75, 0.42, 14.5), (0.5, 0.08, 2.2), "wood", sides="nseu")       # and a bench along it
    b.hit((px0 + 0.75, 0.22, 14.5), (0.5, 0.44, 2.2))
    for x in (px0 + 0.2, px1 - 0.2):
        b.block((x, 2.62, 14.6), (0.24, 0.24, 3.0), "timber", sides="ewd")
    b.block(((px0 + px1) / 2, 2.62, pz - 0.25), (px1 - px0, 0.24, 0.22), "timber", sides="nsewud")
    pmx = (px0 + px1) / 2
    for s in (-1, 1):
        b.slope([(pmx, 4.05, S), (pmx, 4.05, pz + 0.3), (pmx + s * 2.6, 2.6, pz + 0.3), (pmx + s * 2.6, 2.6, S)], "shingle", under="boards", edge="timber", thick=0.18, edges=(1, 2))
    b.block((pmx, 3.3, pz - 0.2), (0.18, 1.2, 0.18), "timber", sides="nsew")
    b.block((pmx, 3.0, pz - 0.06), (2.4, 0.44, 0.08), "timber", pics={"s": k["name"]}, sides="nsewud")   # the hall's name
    b.block((pmx, 2.45, 15.0), (0.25, 0.35, 0.25), "lamp", sides="nsewd")
    old.door(b, "x", fz, 1, front[0], m, leaves=2)

    # --- the kitchen wing ---
    kmz = (KN + KS) / 2
    south, eastw, gn = [(4.4, 1.1, 0.0, 2.2), (7.6, 2.2, 1.1, 2.2)], [(-6.2, 1.2, 1.1, 2.2), (-10.6, 2.0, 1.1, 2.2)], (5.4, 0.9, 1.5, 2.2)
    old.wall(b, "x", KS - T / 2, E, KE, 2.7, "brick", south, line="lined", out=1, glazed=south[1:])
    old.wall(b, "x", KN + T / 2, E, KE, 2.7, "brick", [gn], line="lined", out=-1, glazed=[gn])
    old.wall(b, "z", KE - T / 2, KN, KS, [(KN, 2.7), (kmz, 4.25), (KS, 2.7)], "brick", eastw, line="lined", out=1, glazed=eastw)
    old.door(b, "x", KS - T / 2, 1, south[0], m)
    b.rect("e", kmz - 0.4, kmz + 0.4, 3.05, 3.55, KE + 0.02, "timber")              # the gable vent
    for zz in (KS + 0.5, KN - 0.5):
        b.slope([(E, 4.35, kmz), (E, 2.62, zz), (KE + 0.5, 2.62, zz), (KE + 0.5, 4.35, kmz)], "shingle", under="wood", edge="timber", thick=0.18, edges=(1, 2))
    b.block(((E + KE) / 2 - 0.15, 2.62, kmz), (KE - E - 0.3, 0.08, KS - KN - 0.6), "plaster", solid=True, sides="d")
    b.block((8.9, 4.4, -11.6), (0.6, 1.9, 0.6), "steel")                            # the range's flue
    b.slope([(3.5, 2.55, KS), (3.5, 2.35, KS + 1.2), (5.4, 2.35, KS + 1.2), (5.4, 2.55, KS)], "timber", under="timber", edge="timber", thick=0.08, solid=False)
    # inside it: the range, sinks under the window, a table to work at, shelves
    b.block((8.2, 0.47, KN + 0.7), (2.6, 0.9, 0.8), "iron", solid=True, pics={"s": k["range"]})
    b.block((8.2, 1.9, KN + 0.65), (2.8, 0.5, 0.7), "steel", sides="sewud")         # the hood
    b.block((KE - 0.65, 0.47, -8.0), (0.7, 0.9, 5.2), "steel", solid=True, pics={"w": k["cupboards"]})
    b.table_at(6.4, 0.0, -8.6, 1.1, 2.6, 0.9)
    b.block((6.3, 1.0, -9.2), (0.4, 0.22, 0.4), "steel")
    b.block((3.35, 0.97, -11.4), (0.4, 1.9, 2.0), "wood", solid=True, pics={"e": k["plates"]}, sides="nseu")
    b.block((6.4, 2.52, -8.6), (0.4, 0.12, 1.6), "lamp", sides="nsewd")

    # --- inside the hall ---
    # the lobby: a low box by the door, coats on its wall
    lz, lx = 10.2, -3.6
    lined = lambda along, at, a, c, y1, gaps=(), t=0.14: b.wall(along, at, a, c, 0.04, y1, 1, "lined", "lined", gaps=gaps, t=t, base=0.04, line_base=0.04)
    lined("x", lz, W, lx, 2.7, [(-6.2, 1.8, 0.0, 2.3)])
    lined("z", lx, lz, S - T, 2.7, [(11.4, 1.1, 0.0, 2.2)])
    b.block(((W + lx) / 2, 2.75, (lz + S - T) / 2), (lx - W + 0.14, 0.1, S - T - lz + 0.14), "wood", solid=True, sides="nsewud")
    b.show("e", 10.45, 12.45, 0.3, 1.8, W + 0.11, k["coats"])
    b.block((-8.3, 2.97, 11.0), (0.9, 0.35, 0.6), "crate")                          # things left on the lobby's roof
    b.block((-7.0, 3.02, 12.0), (0.6, 0.45, 0.6), "curtain")
    # the aisle: posts, a washroom at the street end, the chair store at the back
    b.block((W, 4.25, (N + S) / 2), (0.24, 0.3, S - N - 0.6), "timber", sides="ewd")
    for z in (-5.6, -1.9, 2.1, 5.6):
        b.post(W, z, 0.04, 4.1, 0.24, "timber")
    lined("z", W, 7.4, S - T, 4.2, [(8.4, 1.0, 0.0, 2.1)])
    lined("z", W, N + T, -7.6, 4.2, [(-8.6, 1.2, 0.0, 2.1)])
    for z in (7.4, -7.6):
        old.wall(b, "x", z, AW + T, W, [(AW + T, 2.75), (W, 4.3)], "lined", t=0.14, line="lined", base=0.04)
    old.door(b, "z", W, 1, (8.4, 1.0, 0.0, 2.1), m, t=0.14, leaf="plank")
    old.door(b, "z", W, 1, (-8.6, 1.2, 0.0, 2.1), m, t=0.14, leaf="plank")
    b.block((-10.9, 0.42, 12.0), (0.5, 0.8, 0.5), "tile", solid=True)
    b.block((-9.6, 0.42, 12.2), (0.5, 0.12, 0.4), "tile", sides="nsewud")
    b.block((-10.9, 0.52, -10.3), (0.62, 0.95, 3.1), "chair", solid=True, pics=dict.fromkeys("nsew", k["stack"]))
    # the trusses
    for z in (-7.6, -4.0, -0.2, 3.7, 7.6):
        b.block(((W + E) / 2, 4.5, z), (E - W, 0.26, 0.2), "timber", sides="nsud")
        b.block((RX, (4.6 + RY - 0.3) / 2, z), (0.18, RY - 0.3 - 4.6, 0.18), "timber", sides="nsew")
        for s in (-1, 1):
            b.beam((RX, 5.2, z), (RX + s * 2.6, roof_y(RX + 2.6) - 0.35, z), 0.14, 0.14, m["timber"])
    for x, z in ((-5.6, -5.8), (-0.4, -5.8), (-5.6, 1.7), (-0.4, 1.7), (-3.0, 6.4)):
        b.block((x, 4.0, z), (0.05, 1.0, 0.05), "iron", sides="ns")
        b.seen.lathe(bl((x, 0, z))[:2], [(3.35, 0.32), (3.65, 0.08)], 6, m["lamp"])
    # the stage: the parish players' set still up
    b.floor(W + 0.07, E - T, N + T, SZ, 0.9, "stage", thick=0.9)
    b.rect("s", W, E - T, 0.04, 0.9, SZ + 0.01, "stage")
    b.wall("x", SZ - 0.1, W, E - T, 0.04, 4.4, 1, "plaster", "plaster", gaps=[(-2.7, 9.8, 0.0, 4.0)], t=0.2)
    b.gable_end("x", SZ - 0.1, [(W, 4.4), (E - T, 4.4), (E - T, 4.5), (RX, 8.1)], 1, "plaster", "plaster", t=0.2)
    b.rect("s", -7.75, 2.35, 3.94, 4.16, SZ + 0.03, "timber")
    old.stair(b, "z", SZ + 1.45, SZ, 0.8, 2.1, 0.04, 0.9, "stage", filled=True)
    c_ = k["curtain"]
    for i in range(4):
        b.show("s", -7.6 + 2.45 * i, -5.15 + 2.45 * i, 3.45, 4.02, SZ - 0.26, c_.uv(0, 2.4, 1.2, 3.2))
    for u, w in ((-7.15, 0.9), (-6.4, 0.6), (1.85, 0.9)):
        b.block((u, 2.45, SZ - 0.36), (w, 3.1, 0.12), "curtain", pics={"s": c_.uv(0, 0, w * 1.3, 3.2), "n": c_.uv(0, 0, w * 1.3, 3.2)}, sides="nsew")
    b.show("s", -6.9, 1.7, 0.9, 4.3, N + 1.3, k["scenery"])
    b.show("n", -6.9, 1.7, 0.9, 4.3, N + 1.27, k["stack"])
    b.hit((-2.6, 2.2, N + 1.3), (8.6, 2.6, 0.3))
    # the floor's old court lines, the piano, the co-op's boxes
    for x, z, sx, s in ((-3.0, -7.6, 8.0, 0.08), (-3.0, 5.4, 8.0, 0.08), (-7.0, -1.1, 0.08, 13.0), (1.0, -1.1, 0.08, 13.0), (-3.0, -1.1, 8.0, 0.08)):
        b.rect("u", x - sx / 2, x + sx / 2, z - s / 2, z + s / 2, 0.056, "line")
    b.block((-5.0, 0.64, -9.9), (1.5, 1.24, 0.65), "timber", solid=True, pics={"s": k["piano"]})
    b.block((-5.0, 0.74, -9.45), (1.3, 0.06, 0.35), "line", sides="sewud")
    b.block((-5.0, 0.27, -8.9), (0.9, 0.5, 0.4), "wood")
    b.table_at(1.9, 0.0, 1.6, 0.8, 7.2, 0.75)                                      # along the yard windows
    for z in (-0.35, 3.45):
        b.block((1.9, 0.9, z), (0.6, 0.3, 2.6), "crate", pics={"e": k["boxes"], "w": k["boxes"]}, sides="nsew")
        a, c = 1.6, 2.2
        b.picture([(c, 1.05, z + 1.3), (c, 1.05, z - 1.3), (a, 1.05, z - 1.3), (a, 1.05, z + 1.3)], k["veg"])
    b.block((1.9, 0.95, 1.55), (0.35, 0.4, 0.35), "steel")                          # the scale
    for x, z, n in ((-5.9, -3.6, 3), (-2.2, -4.6, 2), (-5.2, 2.9, 3)):
        b.table_at(x, 0.0, z, 1.8, 0.8)
        for i in range(n):
            b.desks.chair(x - 0.6 + 0.6 * i, 0.04, z + 0.65, "n")
        b.desks.chair(x - 0.1, 0.04, z - 0.65, "s")
    b.show("e", 11.95 - 0.2, 12.65, 1.15, 2.05, lx + 0.09, k["pinned"])            # the notice board

    # --- the yard: beds, picnic tables, the old bell, the cart, a fence with the gate left open ---
    for x, z, sx, s in ((10.7, 5.6, 4.0, 1.3), (11.3, 8.2, 2.8, 1.3), (10.4, 11.0, 3.4, 1.7)):
        b.block((x, 0.21, z), (sx, 0.42, s), "wood", solid=True, pics={"u": k["bed"]})
        for i in range(int(sx / 0.9)):
            b.seen.lathe(bl((x - sx / 2 + 0.5 + i * 0.9, 0, z + 0.2 * (-1) ** i))[:2], [(0.42, 0.24), (0.85, 0.0)], 4, m["greens" if i % 2 else "greens_b"], turn=20 + 30 * i)
    for x, z in ((6.0, -1.0), (10.6, -0.4)):
        b.table_at(x, 0.0, z, 2.0, 0.8)
        for s in (-1, 1):
            b.block((x, 0.44, z + s * 0.75), (2.0, 0.06, 0.28), "wood", sides="nsewud")
            b.hit((x, 0.22, z + s * 0.75), (2.0, 0.44, 0.28))
            b.block((x, 0.21, z + s * 0.75), (1.4, 0.42, 0.08), "timber", sides="nsew")
    # the bell of the church that was here before, on a timber frame
    for s in (-1, 1):
        b.beam((1.9 + s * 0.75, 0.0, 15.3), (1.9 + s * 0.5, 2.3, 15.3), 0.16, 0.16, m["timber"])
    b.block((1.9, 2.35, 15.3), (1.5, 0.18, 0.2), "timber", sides="nsewud")
    b.block((1.9, 0.06, 15.3), (2.2, 0.12, 0.9), "stone")
    b.seen.lathe(bl((1.9, 0, 15.3))[:2], [(1.45, 0.4), (1.62, 0.3), (2.0, 0.24), (2.2, 0.1)], 8, m["bell"])
    b.hit((1.9, 1.2, 15.3), (1.7, 2.4, 0.3))
    # the hand cart
    b.block((8.6, 0.76, 3.2), (1.7, 0.36, 1.0), "crate", solid=True, pics={"u": k["veg"].uv(0, 0, 1.2, 0.6)}, sides="nsewud")
    for s, w in ((-1, "n"), (1, "s")):
        for q, d in ((w, 0.03), ({"n": "s", "s": "n"}[w], -0.03)):
            b.disc(q, (8.5, 0.42, 3.2 + s * (0.6 + d)), 0.42, None, 9, uv=k["wheel"])
        b.beam((7.8, 0.62, 3.2 + s * 0.35), (6.9, 0.2, 3.2 + s * 0.3), 0.05, 0.05, m["wood"])

    # the fence: boards along the east and the street, none by the walk
    def fence(p, q):
        n = max(1, round(math.dist(p, q) / 3.0))
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            b.block((x, 0.45, z), (0.12, 1.3, 0.12), "timber")
        for y in (0.4, 0.85):
            b.beam((p[0], y, p[1]), (q[0], y, q[1]), 0.05, 0.18, m["timber"])
        b.beam((p[0], 0.5, p[1]), (q[0], 0.5, q[1]), 0.12, 1.0, m["timber"], solid=True, seen=False)
    fence((14.52, -15.0), (14.52, 18.4))
    fence((14.52, 18.4), (7.4, 18.4))
    fence((5.0, 18.4), (-3.2, 18.4))
    fence((7.4, 18.4), (7.9, 16.3))                                              # the gate, swung in
    # the board out on the street, the bins behind, the oil tank
    b.block((-9.8, 1.45, 17.6), (1.9, 1.1, 0.1), "timber", pics={"s": k["board"], "n": k["board"]})
    b.block((-9.8, 2.06, 17.6), (2.2, 0.12, 0.3), "timber", sides="nsewud")
    for x in (-10.8, -8.8):
        b.block((x, 0.95, 17.6), (0.12, 2.1, 0.14), "timber", solid=True, sides="nsew")
    for x, z in ((4.4, -15.2), (5.4, -15.1)):
        b.block((x, 0.55, z), (0.8, 1.1, 0.8), "bin", solid=True, sides="nsew")
        b.block((x, 1.13, z + 0.03), (0.86, 0.08, 0.88), "iron")
    b.seen.disc(bl((-3.0, 1.0, -15.9)), 0.55, 1.8, m["steel"], axis="x", sides=8)
    for x in (-3.6, -2.4):
        b.block((x, 0.3, -15.9), (0.12, 0.6, 0.8), "iron", sides="nsew")
    b.hit((-3.0, 0.8, -15.9), (1.8, 1.6, 1.1))

    notes = ("Oxgate north side: the Mill Street church hall and its yard, a lot of about 30 x 38 m. A parish hall of "
             "1926: brown brick to the sills, stucco and dark timber over, one green shingle roof (8.5 m) whose west slope "
             "runs on over a low aisle and whose front gable is clipped. Step-free 1.8 m doors in a timber porch on Mill "
             "Street, left of the big window. Walkable inside: lobby, hall open to its trusses, stage (0.9 m, up a flight), "
             "washroom, chair store, kitchen with a hatch and its own yard door. The co-op's vegetable boxes, beds and hand "
             "cart; the bell of an older church on a frame. One image, 1024 across, painted by the script; the stucco is the role "
             "`wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        y_e, y_w = roof_y(E), roof_y(AW)
        f.poly([(AW, 0, S), (E, 0, S), (E, y_e, S), (AW, y_w, S)], (0, 0, 1), proud=0.3)
        f.poly([(AW, y_w, S), (E, y_e, S), (RX + half, CLIP, S), (RX - half, CLIP, S)], (0, 0, 1), proud=0.3)
        f.poly([(AW, 0, N), (E, 0, N), (E, y_e, N), (AW, y_w, N)], (0, 0, -1), proud=0.3)
        f.poly([(AW, y_w, N), (E, y_e, N), (RX, RY, N)], (0, 0, -1), proud=0.3)
        f.box(AW, E, 0, y_w, N, S, "w", proud=0.3)
        f.poly([(E, 0, KS), (E, 0, S), (E, y_e, S), (E, y_e, KS)], (1, 0, 0), proud=0.3)
        f.poly([(E, 2.6, N), (E, 2.6, KS), (E, y_e, KS), (E, y_e, N)], (1, 0, 0), proud=0.3)
        f.poly([(xe, roof_y(xe), ze), (xe, roof_y(xe), zb), (RX, RY, zb), (RX, RY, rz), (RX + half, CLIP, ze)], (0.5, 1, 0), proud=0.5)
        f.poly([(xw, roof_y(xw), zb), (xw, roof_y(xw), ze), (RX - half, CLIP, ze), (RX, RY, rz), (RX, RY, zb)], (-0.5, 1, 0), proud=0.5)
        f.poly([(RX - half, CLIP, ze), (RX + half, CLIP, ze), (RX, RY, rz)], (0, 1, 1), proud=0.5)
        f.box(E, KE, 0, 2.7, KN, KS, "nse", proud=0.3)
        f.poly([(KE, 2.7, KN), (KE, 2.7, KS), (KE, 4.25, kmz)], (1, 0, 0), proud=0.3)
        for zz, s in ((KS + 0.5, 1), (KN - 0.5, -1)):
            f.poly([(E, 4.35, kmz), (E, 2.62, zz), (KE + 0.5, 2.62, zz), (KE + 0.5, 4.35, kmz)], (0, 1, s * 0.4), proud=0.5)
        f.box(-7.65, -6.75, 5.6, 8.5, -6.4, -5.6, "nsewu")
        for s in (-1, 1):
            f.poly([(pmx, 4.05, S), (pmx, 4.05, pz + 0.3), (pmx + s * 2.6, 2.6, pz + 0.3), (pmx + s * 2.6, 2.6, S)], (s * 0.5, 1, 0), deep=0.5, proud=0.5)
        f.poly([(px0, 2.4, pz), (px1, 2.4, pz), (pmx + 0.3, 3.9, pz), (pmx - 0.3, 3.9, pz)], (0, 0, 1), deep=0.6, proud=0.5)
    b.unflicker = True
    b.finish(notes, tints={"wall": "#ddcfa8"}, shots=(("front", 32, 15, 0.9), ("back", 146, 18, 0.9)), middle=(-1.5, 2.6, 0.0), far=far,
             eyes=((-6.2, 1.7, 20.5, 0), (9.5, 1.7, 14.0, 315), (-3.4, 1.7, 8.6, 0), (-4.0, 1.7, -8.4, 170), (7.6, 1.7, -4.6, 340), (-8.4, 1.7, 1.0, 60)))


if __name__ == "__main__":
    build()
