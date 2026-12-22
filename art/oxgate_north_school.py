"""Oxgate north side: North School (`oxgate_north_school`), the bright one, 1957.

One storey of blond brick, glass and enamel panels, built the year the streets round it were.
Classrooms either side of a long corridor lit from above; a folded roof, like a paper fan,
over the glass lobby and out over the door on Mill Street; a round kindergarten at the west
end; a hall under a barrel roof at the east with a mosaic the first pupils laid on its blank
front. A slab of a chimney stands off the middle. The yard is behind.

Everything is on one floor and walkable: lobby, corridor, five classrooms, kindergarten,
washrooms, office, staff room, the hall with its kitchen, and five doors out.

The outline, the folds, posts, desks and what a body meets are shapes. Brick, window walls, enamel, the mosaic, lockers,
the clock and the names are paint, in one image made here.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (64 x 32 m).

    python3 art/build.py oxgate_north_school
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
import oc_painter as op
import oc_painter_civic as cv
from oc_game import bl
from oc_painter_civic import Civic, inner_window, old, outer_window

T = 0.3
door, footing, loft, pad, sheet, table, wall = old.door, old.footing, old.loft, old.pad, old.sheet, old.table, old.wall
NAME = "oxgate_north_school"
PLAIN = {
    "aqua": "#4f9f9c", "mustard": "#d3a236", "coral": "#cb6549", "white": "#e9e6da", "frame": "#dfe0d8", "plaster": "#ebe6d6", "wood": "#b58a57", "iron": "#3a3d40",
    "steel": "#b4b9ba", "tile": "#e4e3da", "stall": "#d3a236", "orange": "#c8552b", "rug": "#5a78a8", "grass": "#6f8a4c", "line": "#f0ecdc", "lamp": "#fbf0c8", "bin": "#3e5d6b",
    "sign_panel": "#efe8d6", "reveal": "#cfc9b6", "string": "#cfc9b6", "desk": "#cdb07d", "kerb": "#a29e94",
}

W, E = -30.0, 12.0                           # the classroom range
CZ = 1.4                                     # half the corridor
N, S = -9.4, 9.2
H = 3.2                                      # underside of the flat roofs
LX0, LX1, LZ = -2.2, 11.9, 10.0              # the lobby and office under the folded roof
GX0, GX1, GN, GS = 12.0, 31.0, -13.0, 6.0    # the hall
SPRING, CROWN = 4.4, 8.4
KX, KZ, KR = -25.2, 8.4, 6.2                 # the round room: middle and half-width across flats


def room_wall(b, along, at, a, c, m, gaps=(), top=H, y=0.04, dado=True, t=0.16):
    """An inside wall, glazed tile to the elbow. gaps: (middle, width)."""
    b.wall(along, at, a, c, y, top, 1, "lined", "lined", gaps=[(u, w, y - 0.04, 2.24) for u, w in gaps], t=t)


def flat_roof(b, x0, x1, z0, z1, m, y=H, thick=0.34):
    """A flat roof with a white edge, gravel over, white board under."""
    b.block(((x0 + x1) / 2, y + thick / 2, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), "white", solid=True, sides="nsewd")
    b.rect("u", x0, x1, z0, z1, y + thick, "roof")


def mosaic(r):
    """A sun over the works' chimneys, a crane, wheat; laid in chips of enamel by the first pupils."""
    r.fill("#ece4cc")
    aqua, blue, coral, gold, brown, grey = "#3f938f", "#4a6c9c", "#c65a3e", "#d8a432", "#86684a", "#8c8a82"
    X, Y = r.X, r.Y
    hill = 0.9 + 0.35 * op.np.sin(X * 1.1 + 0.6)
    r.fill(blue, (Y < 0.55) * op.np.ones_like(X))
    r.fill(aqua, (Y < hill) * (Y > 0.35 + 0.12 * op.np.sin(X * 3.2)))
    r.fill("#7fa65a", (Y < hill) * (Y > hill - 0.22))
    for x, w, h in ((0.75, 0.5, 2.5), (1.6, 0.42, 3.0)):
        r.fill(coral, r.box(x, 0.8, x + w, h))
        r.fill("#ece4cc", r.box(x, h - 0.35, x + w, h - 0.2))
    r.fill(brown, r.box(2.2, 0.8, 3.4, 1.9))
    for i in range(3):
        r.fill(gold, r.box(2.35 + i * 0.35, 1.3, 2.55 + i * 0.35, 1.6))
    for x, y, a, b_ in ((1.0, 2.85, 0.5, 0.16), (1.6, 3.05, 0.6, 0.18), (2.0, 3.45, 0.75, 0.2), (2.8, 3.65, 0.6, 0.16)):
        r.fill(grey, r.oval(x, y, a, b_))
    cx, cy = 5.2, 3.1
    for i in range(16):
        a = i * op.math.tau / 16
        r.fill(gold if i % 2 else coral, r.line(cx + 0.95 * op.math.cos(a), cy + 0.95 * op.math.sin(a), cx + 1.3 * op.math.cos(a), cy + 1.3 * op.math.sin(a), 0.13, 0.03))
    r.fill(gold, r.oval(cx, cy, 0.85, 0.85))
    r.fill(coral, r.oval(cx, cy, 0.5, 0.5))
    r.fill(gold, r.oval(cx, cy, 0.26, 0.26))
    for q in ((5.7, 0.7, 5.8, 1.7, 0.08), (6.0, 0.7, 5.9, 1.7, 0.08), (5.45, 1.75, 6.5, 2.0, 0.5), (6.45, 2.0, 6.65, 2.75, 0.13), (6.62, 2.75, 7.15, 2.65, 0.10)):
        r.fill("#3f5c86", r.line(*q))
    r.fill("#f4efe0", r.line(5.5, 1.72, 6.2, 1.86, 0.18))
    for x, h in ((7.6, 2.9), (8.05, 3.3), (8.5, 3.0), (8.95, 2.7), (9.25, 3.1)):
        r.fill(gold, r.line(x, 0.8, x + 0.05, h, 0.07))
        for k in range(5):
            for s in (-1, 1):
                r.fill(gold if k % 2 else "#e6bc5a", r.oval(x + 0.05 + s * 0.09, h - 0.1 * k * 1.3, 0.09, 0.075))
    n, m_ = int(r.mw / 0.12), int(r.mh / 0.12)                                      # the chips
    tone = r.rng.uniform(0.86, 1.10, (m_ + 2, n + 2)).astype(op.np.float32)
    i, j = op.np.floor(X / 0.12).astype(int), op.np.floor(Y / 0.12).astype(int)
    r.px[:] = op.np.clip(r.px * tone[j, i][..., None], 0, 1)
    r.shade(((X / 0.12 - i) < 0.14) + ((Y / 0.12 - j) < 0.14) > 0, "#6a5f50", 0.35)
    r.fill("#dcdacd", 1 - r.box(0.09, 0.09, r.mw - 0.09, r.mh - 0.09))
    r.drip(8.4, r.mh, 1.2, 0.2, op.STAIN, 0.35)


def paint(b):
    m, k = b.m, {}
    r = b.piece(31, 4.4, 33, wrap=True)
    op.brick(r, "wall")
    r.shade(op.ramp(r.Y, 3.6, 4.4), "#7a746a", 0.25)
    for _ in range(16):
        r.drip(r.rng.uniform(0, r.mw), r.rng.uniform(3.0, 4.4), r.rng.uniform(0.6, 2.4), r.rng.uniform(0.05, 0.16), "#8c857c", r.rng.uniform(0.15, 0.35))
    b.paint("brick", r, "strip", role="wall", anchor="zero")
    r = b.piece(31, 1.2, 33, wrap=True)
    op.brick(r, "#94764f")
    b.paint("brick_dark", r, "strip")
    r = b.piece(31, 3.3, 33, wrap=True)                                    # glazed tile to the elbow, then plaster
    cv.lined(r, "#a9c4b9", "#efe9d8", 1.2, matchboard=False, rail="#5f9a94", top=None, skirting="#5a5046")
    f = r.box(0, 0.16, r.mw, 1.15)
    r.shade(f * (((r.X / 0.2) % 1.0 < 0.07) + ((r.Y / 0.2) % 1.0 < 0.07) > 0), "#4e6a62", 0.35)
    b.paint("lined", r, "strip")
    r = b.piece(31, 2.0, 33, wrap=True)
    cv.tiles(r, "#c4bfac", "#b1ac98", 0.5)
    b.paint("floor", r, "strip")
    r = b.piece(31, 1.4, 33, wrap=True)
    r.fill("#92a69d")
    r.mottle(0.06, 0.05, 0.22)
    r.shade(((r.X / 1.55) % 1.0 < 0.02) + (r.Y < 0.03) > 0, "#5a6660", 0.6)
    b.paint("hall_floor", r, "strip")
    r = b.piece(31, 1.4, 33, wrap=True)
    cv.boards(r, "#cda067", 0.14)
    b.paint("gym_floor", r, "strip")
    r = b.piece(31, 2.2, 33, wrap=True)
    r.fill("#98958b")
    r.mottle(0.05, 0.05, 0.16)
    r.mottle(2.4, 1.6, 0.14)
    r.shade(r.noise(1.8, 0.9) ** 2, op.SOOT, 0.35)
    r.shade((r.X / (r.mw / 8)) % 1.0 < 0.012, op.NIGHT, 0.5)
    b.paint("roof", r, "strip")
    r = b.piece(31, 2.2, 33, wrap=True)
    cv.seamed(r, "#a5aaa6", 0.62, 14, "#6d675a")
    b.paint("barrel", r, "strip", slide=0.0)
    r = b.piece(31, 1.8, 28, wrap=True)
    cv.ground(r, "#5a5b5c")
    b.paint("asphalt", r, "strip")
    r = b.piece(31, 1.8, 28, wrap=True)
    cv.ground(r, "#aaa69c", joint=1.8)
    b.paint("paving", r, "strip")
    r = b.piece(31, 0.62, 33, wrap=True)                                   # the strip of glass over the corridor
    op.window(r, 0, 0, 0.001, 0.001)
    r.fill("#dfe0d8")
    for i in range(20):
        w = r.mw / 20
        op.pane(r, i * w + 0.05, 0.05, (i + 1) * w - 0.05, 0.57, 0.0, seed_x=i * 0.7, warm=0.5 if i % 7 == 2 else 0.0)
    b.paint("clerestory", r, "strip")

    # the window walls, by the bay
    papers = lambda r, x0, y0, x1, y1: [r.fill(c, r.box(x0 + 0.2 + i * 0.5, y0 + 0.12 + 0.1 * (i % 2), x0 + 0.52 + i * 0.5, y0 + 0.52 + 0.1 * (i % 2)), 0.95) for i, c in enumerate(("#efe8d6", "#d8a23c", "#efe8d6"))]
    for key, c, q, x in (("aqua", "#4a9995", (0.25, 0.25), None), ("aqua2", "#4a9995", (0.0, 0.5), papers), ("mustard", "#d3a236", (0.35, 0.0), None), ("coral", "#c65f44", (0.0, 0.0), papers)):
        r = b.piece(2.35, 3.2, 36)
        cv.bay(r, c, blinds=q, extra=x, seed=len(k) * 1.7, glow=0.35 if key == "mustard" else 0.0)
        k[key] = r
    r = b.piece(2.35, 3.2, 30)
    cv.bay_inside(r)
    k["in"] = r
    r = b.piece(1.6, 2.55, 40)                                             # the lobby's glass, to the ground
    cv.bay(r, None, head=2.45, lights_=1, blinds=(), post=0.07)
    k["lobby"] = r
    for key, c, tall in (("kg_aqua", "#4a9995", 0.0), ("kg_coral", "#c65f44", 0.3), ("kg_mustard", "#d3a236", 0.0)):
        r = b.piece(3.3, 3.3, 33)
        cv.bay(r, c, sill=0.58, head=2.9, blinds=(tall, 0.0, 0.0), lights_=2, seed=len(k) * 1.1, extra=cut_outs if key != "kg_mustard" else None)
        k[key] = r
    k["kg_in"] = r = b.piece(3.3, 3.3, 28)
    cv.bay_inside(r, sill=0.58, head=2.9, seed=3.0)

    e = "#e6e6dc"
    ow = lambda w, h, cols, rows, px=36, **q: outer_window(b, w, h, cols, rows, e, e, sides=0.06, sill=0.08, head=0.06, joints=0, px=px, **q)
    iw = inner_window(b, 2.4, 1.4, 3, 1, wall="#efe9d8", px=28)
    b.windows = {(1.0, 0.7): (ow(1.0, 0.7, 1, 1, blinds=()), iw), (1.1, 1.65): (ow(1.1, 1.65, 1, 2, blinds=(0.4,)), iw), (3.0, 1.4): (ow(3.0, 1.4, 4, 1, blinds=(0.5, 0.5, 0.2, 0.5)), iw),
                 (2.6, 1.6): (ow(2.6, 1.6, 3, 2, blinds=(), meet=None), iw)}
    r = b.piece(3.2, 1.5, 33)                                              # glass block
    r.fill("#e0e2d8")
    r.blocks("#b6cec9", 0.2, 0.1875, 0.03, "#e4e6dc", vary=0.10, offset=0.0, lip=0.2)
    r.light(r.noise(0.5, 0.3) ** 2, "#ffffff", 0.4)
    r.fill("#d9dacf", 1 - r.box(0.05, 0.05, r.mw - 0.05, r.mh - 0.05))
    k["block"] = r
    b.windows[(3.8, 1.5)] = (cv.Picture(r, 3.1, 1.4, (0.05, 0.05, 0.05, 0.05)),) * 2

    b.doors = {}
    for key, c, g in (("door", "#c65f44", True), ("iron", "#45494c", False)):
        r = b.piece(1.0, 2.35, 40)
        cv.panel_door(r, c, glass=g, kick="#b4b9ba")
        b.doors[key] = r
    r = b.piece(4.6, 0.55, 48)
    cv.signboard(r, "NORTH SCHOOL", "#efe8d6", "#2f6f6c", serif=False)
    k["name"] = r
    r = b.piece(3.0, 0.5, 40)
    cv.signboard(r, "VISITORS THIS WAY", "#cb6549", "#f6efdc", serif=False)
    k["office"] = r
    r = b.piece(9.6, 4.4, 33)
    mosaic(r)
    k["mosaic"] = r
    r = b.piece(1.5, 1.5, 36)
    cv.clock(r, face="#f4f1e4", rim="#4f9f9c", at=(8, 47), numerals=False)
    k["clock"] = r
    for key, c in (("l_aqua", "#4f9f9c"), ("l_mustard", "#d3a236"), ("l_coral", "#cb6549")):
        r = b.piece(4.62, 1.76, 28)
        cv.locker_fronts(r, c, 11)
        k[key] = r
    r = b.piece(4.2, 1.5, 30)
    cv.blackboard(r, ("MONDAY", "SPELLING  9-15"), colour="#3a5a48", frame="#b58a57")
    k["board"] = r
    r = b.piece(4.2, 1.5, 30)
    cv.blackboard(r, ("OUR MOON", "H2O"), colour="#3a5a48", frame="#b58a57")
    k["board2"] = r
    r = b.piece(3.4, 0.7, 30)
    cv.pinned(r, n=8)
    k["pinned"] = r
    r = b.piece(3.0, 1.9, 33)                                              # the lobby's case
    r.fill("#b58a57")
    r.fill("#24302f", r.box(0.10, 0.60, 2.9, 1.8))
    for y in (0.60, 1.20):
        r.fill("#8a6842", r.box(0.1, y - 0.03, 2.9, y))
        for i in range(6):
            x, h = 0.35 + i * 0.45, r.rng.uniform(0.2, 0.42)
            r.fill(("#d0a548", "#c4c8c8", "#cb6549", "#4f9f9c")[int(r.rng.integers(4))], r.poly([(x - 0.09, y), (x + 0.09, y), (x + 0.03, y + h * 0.4), (x + 0.12, y + h), (x - 0.12, y + h), (x - 0.03, y + h * 0.4)]))
    r.light(r.line(0.5, 0.6, 1.2, 1.8, 0.16, 0.05), "#cfe6e6", 0.25)
    k["case"] = r
    r = b.piece(1.8, 1.05, 32)
    r.fill("#efe8d6")
    r.raised(0, 0, 1.8, 1.05, 0.05)
    r.fill("#c8552b", r.box(0.55, 0.12, 1.25, 0.62) - r.box(0.61, 0.18, 1.19, 0.56))
    k["hoop"] = r
    r = b.piece(1.7, 1.0, 28)
    r.fill("#b23a33")
    r.fill("#e9dcb4", r.oval(0.85, 0.5, 0.3, 0.3))
    r.fill("#b23a33", r.oval(0.85, 0.5, 0.2, 0.2))
    k["flag"] = r
    r = b.piece(4.0, 4.0, 20)                                              # the round rug
    r.fill("#5a78a8")
    for q, c in ((1.45, "#d3a236"), (1.25, "#5a78a8"), (0.9, "#cb6549"), (0.6, "#efe8d6")):
        r.fill(c, r.oval(2, 2, q, q))
    r.mottle(0.08, 0.08, 0.12)
    k["rug"] = r
    b.name_all(k, {"board": "blackboard", "board2": "blackboard", "in": "window bay from inside", "aqua": "window bay blue", "aqua2": "window bay blue papers", "mustard": "window bay yellow", "coral": "window bay red", "lobby": "lobby glass", "kg_aqua": "round room window blue", "kg_coral": "round room window red", "kg_mustard": "round room window yellow", "kg_in": "round room from inside", "name": "school name", "office": "office sign", "l_aqua": "lockers blue", "l_mustard": "lockers yellow", "l_coral": "lockers red", "pinned": "pin board", "case": "lobby case", "hoop": "backboard", "rug": "round rug"})
    b.name_all(b.doors, {"door": "door leaf", "iron": "boiler door"})
    b.plains(PLAIN)
    g = b.plain("#7f9fa8", 24, draw=cv.glazed)
    b.paint("glass", g)
    b.paint("block", k["block"])
    b.desks = cv.Desks(b, "#cdb07d", "#4f9f9c", "#9aa0a2", px=40)
    b.tables = cv.tables(b, "#cdb07d", "#8c9294")
    b.levels, b.casing_role = [0.04], "white"
    return k


def cut_outs(r, x0, y0, x1, y1):
    for i, c in enumerate(("#d8a23c", "#efe8d6", "#c65f44", "#efe8d6", "#7fa65a", "#4a6c9c")):
        r.fill(c, r.oval(x0 + 0.3 + i * 0.5, y0 + 0.4 + 0.16 * (i % 2), 0.13, 0.15), 0.95)


def barrel_room(x, y, z):
    k = (x - (GX0 + GX1) / 2) / ((GX1 - GX0) / 2 + 0.35)
    return GX0 + 0.1 < x < GX1 - 0.1 and GN + 0.1 < z < GS - 0.1 and 0 <= y < SPRING - 0.1 + (CROWN - SPRING) * math.sqrt(max(0.0, 1 - k * k)) * 0.96 - 0.1


def build():
    oc.reset()
    rv_ = KR / math.cos(math.pi / 12)
    ring12 = [(KX + rv_ * math.sin(math.radians(30 * i - 15)), KZ + rv_ * math.cos(math.radians(30 * i - 15))) for i in range(12)]
    rooms = [(W + 0.1, E, 0.0, H + 0.02, N + 0.12, CZ), (W + 0.1, E, 0.0, 4.14, -CZ, CZ), (-17.1, LX0, 0.0, H + 0.02, CZ, S - 0.12), (LX0 + 0.1, LX1 - 0.1, 0.0, 3.7, CZ, LZ - 0.06),
             (KX - 1.05, KX + 1.05, 0.0, 2.45, CZ, KZ - KR + 0.3), cv.prism(ring12, 0.0, 3.2),
             lambda x, y, z: (x - KX) ** 2 + (z - KZ) ** 2 < 30 and 3.2 <= y < 5.2 - 0.38 * math.hypot(x - KX, z - KZ), barrel_room]
    b = Civic(NAME, cv.Sheet(1024, 1408, seed=1957), rooms, px=40)
    k = paint(b)
    m = b.m
    glazing = lambda b, along, at, out, a, c, colours, m: old.glazing(b, along, at, out, a, c, [k[q] for q in colours], k["in"], H)

    # --- the ground ---
    pad(b, W, E, N, -CZ, m["floor"])
    pad(b, W, E, -CZ, CZ, m["hall_floor"])
    pad(b, -17.2, LX0, CZ, S, m["floor"])
    pad(b, LX0, 6.3, CZ, LZ, m["hall_floor"])
    pad(b, 6.3, E, CZ, LZ, m["floor"])
    pad(b, GX0, GX1, GN, GS, m["gym_floor"])
    pad(b, 7.0, E, -12.0, N, m["paving"])
    footing(b, W, E, N, CZ, m["brick_dark"])
    footing(b, -17.2, E, CZ, S, m["brick_dark"])
    footing(b, GX0, GX1, GN, GS, m["brick_dark"])
    pad(b, LX0 - 0.4, 7.0, LZ, 16.0, m["paving"])
    pad(b, -17.2, LX0 - 0.4, 14.2, 16.0, m["paving"])
    pad(b, 7.0, 30.0, 14.2, 16.0, m["paving"])
    pad(b, -28.0, 7.0, -15.9, N, m["asphalt"])

    # --- the north range: brick ends, bays of panels and glass on the yard ---
    bz = N + 0.1
    wall(b, "z", W + T / 2, N, CZ, H, m["brick"], [(0.0, 1.8, 0.0, 2.3)], line="lined", out=-1)
    door(b, "z", W + T / 2, -1, (0.0, 1.8, 0.0, 2.3), m, leaves=2, frame="white")
    glazing(b, "x", bz, -1, W + 0.2, -20.5, ("aqua", "aqua2", "mustard", "aqua"), m)
    glazing(b, "x", bz, -1, -20.5, -11.3, ("aqua2", "coral", "aqua", "aqua2"), m)
    wash = [(-10.4, 1.0, 2.2, 2.9), (-9.2, 1.0, 2.2, 2.9), (-6.8, 1.6, 2.2, 2.9)]
    wall(b, "x", N + T / 2, -11.3, -5.3, H, m["brick"], wash, line="lined", out=-1, glazed=wash)
    glazing(b, "x", bz, -1, -5.3, 3.7, ("mustard", "aqua2", "aqua", "aqua"), m)
    wall(b, "x", N + T / 2, 3.7, E, H, m["brick"], [(4.8, 1.4, 0.0, 2.3), (6.6, 0.9, 1.0, 2.6)], line="lined", out=-1, glazed=[(6.6, 0.9, 1.0, 2.6)])
    door(b, "x", N + T / 2, -1, (4.8, 1.4, 0.0, 2.3), m, frame="white")
    flat_roof(b, W - 0.7, E, N - 0.9, -CZ - 0.1, m)
    # --- the south classrooms ---
    wall(b, "z", -17.2 + T / 2, CZ, S, H, m["brick"], [(3.4, 1.2, 1.0, 2.7)], line="lined", out=-1, glazed=[(3.4, 1.2, 1.0, 2.7)])
    glazing(b, "x", S - 0.1, 1, -17.0, -9.7, ("mustard", "aqua", "aqua"), m)
    wall(b, "x", S - T / 2, -9.7, -8.7, H, m["brick"], line="lined", out=1)
    glazing(b, "x", S - 0.1, 1, -8.7, LX0, ("aqua", "aqua", "coral"), m)
    flat_roof(b, -17.9, LX0 - 0.1, CZ + 0.1, S + 1.0, m)
    b.box((-9.2, 2.2, S + 0.35), (0.3, 4.4, 1.3), m["brick"], solid=True)        # a fin wall between them, up through the roof
    # the corridor: its roof stands up on two strips of glass
    wall(b, "x", CZ, W, -17.2, H + 0.1, m["brick"], [(KX, 1.8, 0.0, 2.3)], t=0.24, line="lined", out=1)
    for z, x1 in ((-CZ, E), (CZ, LX0)):
        for side, d in (("n", -0.03), ("s", 0.03)):
            b.rect(side, W, x1, 3.53, 4.15, z + d, "clerestory")
        b.box(((W + x1) / 2, 3.42, z), (x1 - W, 0.3, 0.2), m["white"], solid=True)
        b.hit(((W + x1) / 2, 3.84, z), (x1 - W, 0.62, 0.1))
    b.box((W + 0.1, 3.72, 0.0), (0.2, 0.9, 2 * CZ), m["aqua"], solid=True)
    flat_roof(b, W - 0.9, E, -CZ - 0.5, CZ + 0.5, m, y=4.15, thick=0.26)

    # --- the folded roof over the lobby and out to the street ---
    lo, hi, half = 3.9, 5.0, 1.25
    fold = [(-3.0 + half * i, hi if i % 2 else lo) for i in range(13)]
    z0, z1 = CZ + 0.5, 13.6
    for (xa, ya), (xb, yb) in zip(fold, fold[1:]):
        front = z1 + (0.7 if ya > yb or xa < 2 else 0.0)                         # the west half runs a little further
        zf = front if xa < 2.1 else z1
        b.slope([(xa, ya, z0), (xa, ya, zf), (xb, yb, zf), (xb, yb, z0)], "white", under="mustard", edge="white", thick=0.13, edges=(1, 3))
    under = [(x, y - 0.14) for x, y in fold]
    wall(b, "x", CZ + 0.45, LX0, LX1, under, "white", bottom=2.7, t=0.14, line="plaster")
    wall(b, "x", LZ, LX0, LX1, under, "glass", bottom=2.55, t=0.05, line="glass")
    b.box(((LX0 + LX1) / 2, 2.55, LZ), (LX1 - LX0, 0.14, 0.2), m["white"])
    front = (0.4, 2.0, 0.0, 2.5)
    for xa, xb in ((LX0 + 0.1, front[0] - 1.0), (front[0] + 1.0, 6.3)):
        n = 1 if xb - xa < 2 else 2
        old.glazing(b, "x", LZ, 1, xa, xb, [k["lobby"]] * n, k["lobby"], 2.5)
    door(b, "x", LZ, 1, front, m, leaves=2, frame="white", t=0.2)
    wall(b, "x", LZ - 0.05, 6.3, LX1, 2.6, m["brick"], [(9.6, 3.2, 1.0, 2.4)], t=T, line="lined", out=1, glazed=[(9.6, 3.2, 1.0, 2.4)])
    wall(b, "z", LX0 + 0.05, S - 0.2, LZ, 4.0, m["brick"], t=0.2)
    b.box((LX0 - 0.05, 3.85, 5.6), (0.14, 0.9, 8.6), m["aqua"], solid=True)
    wall(b, "z", LX1 - 0.05, GS - 0.1, LZ, 3.95, m["brick"], t=0.24, line="lined", out=1)
    for x in (-1.75, 5.75):                                                      # V legs, one pair wider than the other
        s = 0.9 if x < 0 else 1.25
        for e_ in (-1, 1):
            b.beam((x, 0.0, 12.8), (x + e_ * s, 3.95 if s > 1 else 4.35, 12.8), 0.12, 0.12, m["white"])
        b.box((x, 0.1, 12.8), (0.6, 0.2, 0.5), m["brick_dark"])
        b.hit((x, 1.0, 12.8), (0.6, 2.0, 0.3))
    b.block((10.0, 2.95, LZ + 0.16), (3.0, 0.5, 0.06), "white", pics={"s": k["office"]})

    # --- the round kindergarten ---
    rv = KR / math.cos(math.pi / 12)

    def corner(i, r):                      # corner between side i-1 and side i; side 0 faces the street
        a = math.radians(30 * i - 15)
        return KX + r * math.sin(a), KZ + r * math.cos(a)
    kind = {0: "coral", 1: "door", 2: "aqua", 3: "brick", 4: "brick", 5: "brick", 6: "in", 7: "brick", 8: "slot", 9: "mustard", 10: "aqua", 11: "aqua"}

    def side(p, q, k0, k1, y0, y1, outer, inner, solid=True, thick=0.2):
        """A piece of one of the twelve sides, k0 to k1 of its length: its outdoor and its indoor face."""
        dx, dz = q[0] - p[0], q[1] - p[1]
        long = math.hypot(dx, dz)
        nx, nz = -dz / long, dx / long                                       # outwards
        a, c = (p[0] + dx * k0, p[1] + dz * k0), (p[0] + dx * k1, p[1] + dz * k1)
        for sgn, name in ((1, outer), (-1, inner)):
            u, v = (a, c) if sgn > 0 else (c, a)
            d = sgn * thick / 2
            pts = [(u[0] + nx * d, y0, u[1] + nz * d), (v[0] + nx * d, y0, v[1] + nz * d), (v[0] + nx * d, y1, v[1] + nz * d), (u[0] + nx * d, y1, u[1] + nz * d)]
            if isinstance(name, str):
                b.poly(pts, name, look=(nx * sgn, 0, nz * sgn), base=0.0 if name == "brick" else None)
            else:
                b.picture(pts, name)
        if solid:
            ring = [(x + nx * e, z + nz * e) for (x, z), e in ((a, -thick / 2), (c, -thick / 2), (c, thick / 2), (a, thick / 2))]
            loft(b, [(x, y0, z) for x, z in ring], [(x, y1, z) for x, z in ring], m["brick"], solid=True, seen=False)
    for i in range(12):
        p, q, r = corner(i, rv), corner(i + 1, rv), kind[i]
        if r == "in":
            side(p, q, 0.0, 0.23, 0.0, 3.3, "brick", "lined")
            side(p, q, 0.77, 1.0, 0.0, 3.3, "brick", "lined")
            side(p, q, 0.23, 0.77, 2.4, 3.3, "brick", "plaster")
        elif r in ("brick", "slot"):
            side(p, q, 0.0, 1.0, 0.0, 3.3, "brick", "lined")
            if r == "slot":                                                    # small peepholes at a child's height, in both faces
                for c, y in ((0.28, 0.9), (0.52, 1.35), (0.74, 0.75)):
                    side(p, q, c - 0.065, c + 0.065, y, y + 0.42, "block", "block", solid=False, thick=0.26)
        elif r == "door":
            side(p, q, 0.0, 0.3, 0.0, 2.35, k["lobby"], k["lobby"])
            side(p, q, 0.68, 1.0, 0.0, 2.35, k["lobby"], k["lobby"])
            side(p, q, 0.0, 1.0, 2.35, 3.3, "white", "white")
        else:
            side(p, q, 0.0, 1.0, 0.0, 3.3, k["kg_" + r], k["kg_in"])
        b.block((p[0], 1.65, p[1]), (0.24, 3.3, 0.24), "white", sides="nsew", solid=True)
        ro, ri = (KR + 0.85) / math.cos(math.pi / 12), 1.35
        a0, a1, c1, c0 = corner(i, ro), corner(i + 1, ro), corner(i + 1, ri), corner(i, ri)
        b.slope([(a1[0], 3.25, a1[1]), (a0[0], 3.25, a0[1]), (c0[0], 5.3, c0[1]), (c1[0], 5.3, c1[1])], "roof", under="wood", edge="white", thick=0.2, edges=(0,))
    b.seen.lathe(bl((KX, 0, KZ))[:2], [(4.95, 1.4), (5.75, 1.4), (6.2, 0.7), (6.3, 0.0)], 12, [m["white"], m["block"], m["block"]], turn=0.0)
    b.slab([corner(i, rv) for i in range(12)], 0.0, 0.04, m["floor"], solid=True, seen=False)
    b.poly([(corner(i, rv)[0], 0.04, corner(i, rv)[1]) for i in range(12)], "floor", look=(0, 1, 0))
    for i in range(12):
        p, q = corner(i, rv + 0.12), corner(i + 1, rv + 0.12)
        b.poly([(p[0], -1.2, p[1]), (q[0], -1.2, q[1]), (q[0], 0.0, q[1]), (p[0], 0.0, p[1])], "brick_dark", look=(p[0] + q[0] - 2 * KX, 0, p[1] + q[1] - 2 * KZ))
    # the link to the corridor
    pad(b, KX - 1.0, KX + 1.0, CZ, KZ - KR, m["hall_floor"])
    for x in (KX - 1.1, KX + 1.1):
        b.wall("z", x, CZ - 0.1, KZ - KR + 0.1, 0.0, 3.2, -1 if x < KX else 1, "brick", "lined", t=0.2, line_base=0.04)
    b.box((KX, 2.5, (CZ + KZ - KR) / 2), (2.4, 0.16, KZ - KR - CZ + 0.1), m["white"], solid=True)
    # what is in it: a rug, low tables, cubbies along the brick side, a play house
    b.disc("u", (KX - 1.6, 0.06, KZ + 0.6), 2.0, "sign_panel", sides=12, uv=k["rug"])
    for x, z, r in ((KX + 2.4, KZ + 2.2, "coral"), (KX + 0.6, KZ + 3.9, "mustard"), (KX + 3.6, KZ - 0.4, "aqua")):
        b.seen.disc(bl((x, 0.5, z)), 0.62, 0.05, m["desk"], axis="z", sides=8)
        b.box((x, 0.25, z), (0.12, 0.5, 0.12), m["steel"])
        b.hit((x, 0.26, z), (0.9, 0.52, 0.9))
        for a in (0.4, 2.3, 4.6):
            b.box((x + 0.85 * math.cos(a), 0.15, z + 0.85 * math.sin(a)), (0.28, 0.3, 0.28), m[r])
    for i, r in enumerate(("aqua", "coral", "mustard", "rug")):
        b.box((KX + 1.9 + 0.62 * i, 0.55, KZ - 4.55 + 0.36 * i), (0.6, 1.1, 0.4), m["wood"], solid=True)
        b.box((KX + 1.86 + 0.62 * i, 0.72, KZ - 4.33 + 0.36 * i), (0.4, 0.3, 0.04), m[r])
    px, pz = KX - 3.9, KZ - 2.2                                                  # the play house
    b.box((px, 0.6, pz - 0.55), (1.3, 1.2, 0.05), m["coral"], solid=True)
    b.box((px - 0.62, 0.6, pz), (0.05, 1.2, 1.1), m["coral"], solid=True)
    b.box((px + 0.45, 0.6, pz + 0.55), (0.4, 1.2, 0.05), m["coral"], solid=True)
    b.gable((px, 1.2, pz), (1.6, 1.4), 0.55, m["aqua"], ridge="x", solid=False)

    # --- the hall under the barrel roof ---
    n = 10
    gm, gr = (GX0 + GX1) / 2, (GX1 - GX0) / 2

    def vault(x):
        k = max(-1.0, min(1.0, (x - gm) / (gr + 0.35)))
        return SPRING + (CROWN - SPRING) * math.sqrt(max(0.0, 1 - k * k)) * 1.0
    xs = [gm - (gr + 0.35) * math.cos(math.pi * i / n) for i in range(n + 1)]
    ring = [(x, SPRING + (CROWN - SPRING) * math.sin(math.pi * i / n)) for i, x in enumerate(xs)]
    for (xa, ya), (xb, yb) in zip(ring, ring[1:]):
        b.slope([(xa, ya, GN - 0.5), (xa, ya, GS + 0.9), (xb, yb, GS + 0.9), (xb, yb, GN - 0.5)], "barrel", under="wood", edge="white", thick=0.28, edges=(1, 3))
    ends = [(GX0, SPRING - 0.1)] + [(x, y - 0.18) for x, y in ring[1:-1]] + [(GX1, SPRING - 0.1)]
    wall(b, "x", GS - T / 2, GX0, GX1, ends, m["brick"], [(28.6, 1.9, 0.0, 2.4)], line="lined", out=1)
    door(b, "x", GS - T / 2, 1, (28.6, 1.9, 0.0, 2.4), m, leaves=2, frame="white")
    hb = [(15.0, 1.2, 0.0, 2.3), (25.4, 2.2, 0.0, 2.6)]
    hi_ = [(18.0, 2.4, 4.6, 6.0), (21.4, 3.0, 4.6, 6.4), (25.2, 2.4, 4.6, 6.0)]
    wall(b, "x", GN + T / 2, GX0, GX1, ends, m["brick"], hb + hi_, line="lined", out=-1, glazed=hi_)
    door(b, "x", GN + T / 2, -1, hb[0], m, frame="white", light=False)
    door(b, "x", GN + T / 2, -1, hb[1], m, leaves=2, frame="white")
    strip = [(z, w, 2.5, 4.0) for z, w in ((-10.6, 2.6), (-6.0, 3.8), (-0.6, 4.4), (3.6, 1.6))]
    wall(b, "z", GX1 - T / 2, GN, GS, SPRING + 0.1, m["brick"], strip, line="lined", out=1, glazed=strip)
    wall(b, "z", GX0 + T / 2, GN, GS, SPRING + 0.1, m["brick"], [(0.0, 1.8, 0.0, 2.4)], line="lined", out=-1)
    door(b, "z", GX0 + T / 2, -1, (0.0, 1.8, 0.0, 2.4), m, leaves=2, frame="white")
    for z in (-8.6, -4.2, 0.2, 4.0):                                             # bent-wood arches
        pts = [(x, y - 0.42) for x, y in ring[1:-1]]
        pts = [(GX0 + 0.45, 0.0)] + [(GX0 + 0.45, SPRING - 0.6)] + pts + [(GX1 - 0.45, SPRING - 0.6), (GX1 - 0.45, 0.0)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            b.beam((xa, ya, z), (xb, yb, z), 0.18, 0.36, m["wood"])
    # the mosaic: a sun over the works' chimneys, a crane, wheat; laid in chips of enamel
    b.show("s", 14.2, 23.8, 1.0, 5.4, GS + 0.03, k["mosaic"])
    # in the hall: a hoop, tables folded out at the kitchen end, a low stage of blocks
    for x0, x1, zz0, zz1 in ((15.0, 27.0, 4.36, 4.44), (15.0, 27.0, -5.44, -5.36), (14.96, 15.04, -5.4, 4.4), (26.96, 27.04, -5.4, 4.4), (19.2, 19.28, 0.2, 4.4), (22.7, 22.78, 0.2, 4.4), (19.2, 22.78, 0.16, 0.24)):
        b.rect("u", x0, x1, zz0, zz1, 0.052, "line")
    cv.hoop(b, 21.0, GS - T - 0.75, "n", k["hoop"], "iron", "orange")
    wall(b, "x", -9.6, GX0 + T, GX1 - T, [(GX0 + T, SPRING - 0.15)] + [(x, y - 0.24) for x, y in ring[1:-1]] + [(GX1 - T, SPRING - 0.15)], "lined",
         [(17.6, 3.6, 1.0, 2.3), (13.2, 1.1, 0.0, 2.2), (25.4, 2.4, 0.0, 2.6)], t=0.16, line="lined", base=0.04)
    b.box((17.6, 1.0, -9.5), (3.8, 0.06, 0.7), m["steel"], solid=True)
    b.box((17.6, 2.45, -9.48), (3.8, 0.3, 0.2), m["coral"])
    b.box((17.6, 0.45, GN + 0.75), (4.6, 0.9, 0.8), m["steel"], solid=True)       # the kitchen
    b.box((19.2, 1.75, GN + 0.7), (1.9, 0.5, 0.8), m["steel"])
    b.box((21.8, 1.0, GN + 1.9), (0.9, 2.0, 0.9), m["white"], solid=True)
    b.wall("z", 22.6, GN + T, -9.6, 0.04, 3.2, 1, "lined", "lined", t=0.14)
    b.box(((GX0 + 22.6) / 2, 3.2, (GN - 9.6) / 2), (22.6 - GX0 - 0.4, 0.1, 3.2), m["plaster"], solid=True)
    for x, z in ((17.0, -7.7), (20.4, -7.4), (24.2, -7.8)):
        table(b, x, z, 2.8, 0.75, m, top="desk", leg="steel")
        for s in (-1, 1):
            for i in range(3):
                b.block((x - 0.95 + 0.95 * i, 0.24, z + s * 0.68), (0.32, 0.48, 0.32), ("coral", "aqua")[(i + int(x)) % 2])
    for x, z, h in ((29.6, -4.6, 0.4), (29.6, -2.6, 0.4), (29.6, -0.6, 0.8)):
        b.box((x, h / 2 + 0.04, z), (1.8, h, 1.9), m["wood"], solid=True)
    for x in (16.5, 21.5, 26.5):
        for z in (-6.4, -2.0, 2.2):
            b.box((x, 5.0, z), (0.5, 0.2, 0.5), m["lamp"])

    # --- the boiler room and the slab chimney ---
    wall(b, "x", -12.0 + 0.12, 7.0, E, 3.6, "brick_dark", [(8.2, 1.2, 0.0, 2.2)], t=0.24, out=-1)
    wall(b, "z", 7.0 + 0.12, -12.0, N, 3.6, "brick_dark", t=0.24, out=-1)
    door(b, "x", -11.88, -1, (8.2, 1.2, 0.0, 2.2), m, shut=True, light=False, leaf="iron", t=0.24)
    b.box((9.5, 3.7, -10.7), (5.2, 0.22, 2.9), m["white"], solid=True)
    b.box((10.6, 6.2, -10.8), (0.75, 12.4, 2.2), m["brick"], solid=True)
    b.box((10.6, 12.45, -10.8), (0.95, 0.16, 2.4), m["white"])
    b.box((10.6, 12.8, -11.2), (0.4, 0.6, 0.5), m["iron"])
    b.disc("w", (10.18, 10.2, -10.8), 0.75, "clock", sides=12, uv=k["clock"])
    b.disc("e", (11.02, 10.2, -10.8), 0.75, "clock", sides=12, uv=k["clock"])

    # --- inside: walls, rooms ---
    room_wall(b, "x", -CZ, W + T, E, m, [(-22.0, 1.1), (-13.0, 1.1), (-9.0, 1.0), (-7.4, 1.0), (-3.6, 1.1), (4.8, 1.5), (7.0, 1.1)], top=3.3)
    room_wall(b, "x", CZ, -17.2, LX0, m, [(-11.2, 1.1), (-3.4, 1.1)], top=3.3)
    for x in (-20.5, -11.3, -8.2, -5.3, 3.7, 5.9):
        room_wall(b, "z", x, N + 0.2, -CZ, m, dado=x in (-8.2, 3.7, 5.9))
    room_wall(b, "z", -9.7, CZ, S - 0.2, m, dado=False)
    room_wall(b, "z", LX0, CZ, S, m, top=3.4)
    wall(b, "z", 6.3, CZ + 0.4, LZ - 0.2, 3.9, "lined", [(5.2, 2.6, 1.05, 2.3), (8.4, 1.1, 0.0, 2.2)], t=0.14, line="lined", base=0.04)   # the office and its hatch
    b.box((6.35, 1.05, 5.2), (0.6, 0.06, 2.8), m["wood"], solid=True)
    room_wall(b, "x", CZ, 6.3, E, m, top=3.3)
    b.desks.room((W + T, -20.6, N + 0.2, -1.5), 0.04, "w", k["board2"], 3, 4, first=2.8, skip=((1, 3),), teacher="wood")
    b.desks.room((-20.4, -11.4, N + 0.2, -1.5), 0.04, "e", k["board"], 4, 3, first=2.8, skip=((0, 2),), teacher="wood")
    b.desks.room((-17.0, -9.8, 1.5, S - 0.2), 0.04, "e", k["board"], 3, 3, first=2.7, teacher="wood")
    b.desks.room((-9.6, LX0 - 0.1, 1.5, S - 0.2), 0.04, "w", k["board2"], 3, 3, first=2.7, skip=((2, 2), (1, 2)), teacher="wood")
    for x, z in ((-3.0, -7.2), (-0.2, -7.4), (2.0, -4.6), (-1.4, -4.4)):        # the art and science room: benches
        b.box((x, 0.44, z), (1.9, 0.88, 0.9), m["aqua"], solid=True)
        b.box((x, 0.91, z), (2.0, 0.06, 1.0), m["iron"])
        for e_ in (-0.5, 0.45):
            seat = (x + e_, 0.3, z + 0.8)
            b.box(seat, (0.34, 0.6, 0.34), m["wood"])
    b.show("w", -7.4, -3.6, 0.95, 2.35, 3.58, k["board"])
    cv.stalls(b, -11.1, -8.4, N + T, 0.04, 2, "s", "stall", "tile")
    cv.stalls(b, -8.0, -5.5, N + T, 0.04, 2, "s", "stall", "tile")
    for x in (-8.5, -5.6):
        b.box((x, 0.8, -4.6), (0.42, 0.2, 1.8), m["tile"], solid=True)
    b.box((9.0, 0.4, -6.0), (2.2, 0.8, 0.9), m["coral"], solid=True)            # the staff room's couch
    b.box((9.0, 0.75, -6.4), (2.2, 0.7, 0.25), m["coral"])
    b.box((11.4, 0.45, -4.0), (0.6, 0.9, 2.6), m["wood"], solid=True)
    b.box((11.4, 1.05, -4.7), (0.4, 0.32, 0.4), m["iron"])                      # the coffee pot
    table(b, 8.6, -3.6, 1.2, 0.8, m, top="desk")
    b.box((9.4, 0.38, 6.4), (1.6, 0.76, 0.8), m["wood"], solid=True)            # the office
    b.desks.chair(9.4, 0.04, 5.6, "s")
    for z, r in ((2.4, "aqua"), (3.2, "steel"), (4.0, "steel")):
        b.box((11.4, 0.7, z), (0.6, 1.4, 0.7), m[r], solid=True)
    # the lobby: a round bench round a planter, a case, a map of the district's bus routes
    b.seen.disc(bl((3.6, 0.24, 6.0)), 1.15, 0.4, m["wood"], axis="z", sides=12)
    b.seen.disc(bl((3.6, 0.4, 6.0)), 0.65, 0.5, m["white"], axis="z", sides=12)
    b.seen.lathe(bl((3.6, 0, 6.0))[:2], [(0.6, 0.12), (1.2, 0.8), (1.9, 0.7), (2.6, 0.0)], 7, m["grass"], turn=17)
    b.hit((3.6, 0.3, 6.0), (1.7, 0.6, 1.7))
    b.block((LX0 + 0.3, 1.0, 4.6), (0.42, 1.9, 3.0), "wood", pics={"e": k["case"]}, solid=True)
    b.show("s", 2.4, 5.8, 1.3, 2.0, CZ + 0.1, k["pinned"])
    # lockers along the corridor, in runs, not all of one colour
    for x0, n_, z, r in ((-28.6, 9, -1, "aqua"), (-19.6, 11, -1, "aqua"), (-2.4, 8, -1, "mustard"), (-16.6, 9, 1, "coral"), (-9.8, 11, 1, "coral")):
        old.lockers(b, x0, n_, z * (CZ - 0.09), "s" if z < 0 else "n", k["l_" + r])
    for x in (-26.0, -18.5, -11.0, -3.5, 4.0, 9.5):
        b.box((x, 4.08, 0.0), (2.4, 0.08, 0.3), m["lamp"])
    for x, z in ((-25.0, -5.4), (-16.0, -5.4), (-13.4, 5.2), (-6.0, 5.2), (-0.8, -5.4), (8.8, -5.0)):
        b.box((x, H - 0.06, z), (2.6, 0.1, 0.4), m["lamp"])
    for x in (-0.5, 4.5):
        b.box((x, 3.55, 6.0), (0.4, 0.4, 0.4), m["lamp"])

    # --- outside: the street front, the yard ---
    b.box((14.0, 0.55, 12.4), (6.4, 1.1, 0.35), m["brick"], solid=True)          # a low wall with the school's name
    b.show("s", 12.3, 16.9, 0.4, 0.95, 12.605, k["name"])
    b.box((17.9, 0.9, 12.4), (0.35, 1.8, 1.6), m["brick"], solid=True)
    cv.flagpole(b, 20.4, 12.2, 8.5, "steel", k["flag"])
    for i, x in enumerate((8.6, 9.5, 10.4)):                                     # bike loops
        for q in (-0.35, 0.35):
            b.box((x, 0.4, 12.6 + q), (0.05, 0.8, 0.05), m["steel"])
        b.box((x, 0.8, 12.6), (0.05, 0.05, 0.75), m["steel"])
    # the climbing dome: ten posts, two rings
    dx, dz, prev = -23.6, -12.9, None
    for i in range(10):
        a, a2 = math.tau * i / 10, math.tau * (i + 1) / 10
        p0 = (dx + 2.1 * math.cos(a), 0.0, dz + 2.1 * math.sin(a))
        p1 = (dx + 1.6 * math.cos(a), 1.15, dz + 1.6 * math.sin(a))
        q1 = (dx + 1.6 * math.cos(a2), 1.15, dz + 1.6 * math.sin(a2))
        b.beam(p0, p1, 0.05, 0.05, m["coral"])
        b.beam(p1, q1, 0.05, 0.05, m["mustard"])
        b.beam(p1, (dx, 2.0, dz), 0.05, 0.05, m["coral"])
    b.solid.lathe(bl((dx, 0, dz))[:2], [(0.0, 2.1), (1.15, 1.6), (2.0, 0.1)], 10, m["brick"])
    # swings: three seats, one of them wound round the bar
    sx, sz = -14.6, -13.4
    for x in (sx - 2.6, sx + 2.6):
        for e_ in (-1, 1):
            b.beam((x, 0.0, sz + e_ * 0.9), (x, 2.5, sz), 0.08, 0.08, m["steel"], solid=True)
    b.beam((sx - 2.7, 2.5, sz), (sx + 2.7, 2.5, sz), 0.09, 0.09, m["steel"])
    for i, (x, y) in enumerate(((sx - 1.6, 0.5), (sx, 0.5), (sx + 1.6, 1.5))):
        for e_ in (-0.2, 0.2):
            b.box((x + e_, (y + 2.5) / 2, sz), (0.025, 2.5 - y, 0.025), m["iron"])
        b.box((x, y, sz), (0.5, 0.05, 0.2), m["iron"])
    # four-square, painted; a tether ball
    for q in (-1.6, 0.0, 1.6):
        b.rect("u", -5.04 + q, -4.96 + q, -14.53, -11.27, 0.055, "line")
        b.rect("u", -6.63, -3.37, -12.94 + q, -12.86 + q, 0.055 + 0.004, "line")
    b.box((1.6, 1.4, -13.2), (0.09, 2.8, 0.09), m["steel"], solid=True)
    b.beam((1.6, 2.75, -13.2), (2.1, 1.3, -13.0), 0.025, 0.025, m["white"])
    b.seen.lathe(bl((2.1, 0, -13.0))[:2], [(1.05, 0.0), (1.12, 0.13), (1.2, 0.14), (1.32, 0.0)], 7, m["mustard"])
    for x in (13.0, 14.3):
        b.box((x + 3.6, 0.6, GN - 0.8), (1.1, 1.2, 0.9), m["bin"], solid=True)
        b.box((x + 3.6, 1.23, GN - 0.8), (1.16, 0.08, 0.96), m["iron"])

    notes = ("Oxgate north side: North School, 1957, on a lot of about 63 x 32 m. One storey of blond brick, glass and enamel "
             "panels: classrooms either side of a corridor with a raised strip of glass, a folded white roof over the glass "
             "lobby and the step-free 2.0 m front doors, a round twelve-sided kindergarten on the west, a hall under a "
             "barrel roof on the east with a mosaic on its front, a slab chimney (12.4 m) off the middle. All walkable: "
             "lobby, office, staff room, five classrooms, kindergarten, washrooms, hall, kitchen; doors to the yard with its climbing dome, swings and "
             "painted four-square. One image, 1024 across, painted by the script; the blond brick is the role `wall`, for the game to tint. The rooms are a part of their own, `inside`.")

    def far(f):
        f.box(W, E, 0, H + 0.34, N - 0.1, CZ, "nsw")
        f.box(W - 0.8, E, H + 0.34, H + 0.34, N - 0.9, CZ, "u")
        f.box(W - 0.9, E, H, 4.41, -CZ - 0.3, CZ + 0.3, "nswu")
        f.box(-17.6, LX0, 0, H + 0.34, CZ, S + 0.3, "swu")
        for (xa, ya), (xb, yb) in zip(fold, fold[1:]):
            f.poly([(xa, ya, z0), (xa, ya, 13.8), (xb, yb, 13.8), (xb, yb, z0)], (0, 1, 0), deep=0.4)
        f.box(LX0, LX1, 0, 4.2, CZ, LZ, "sw", deep=0.8)
        oct_ = [(KX + 6.9 * math.sin(math.radians(45 * i - 22.5)), KZ + 6.9 * math.cos(math.radians(45 * i - 22.5))) for i in range(8)]
        for i in (0, 1, 2, 3, 5, 6, 7):
            p, q = oct_[i], oct_[(i + 1) % 8]
            mx, mz = p[0] + q[0] - 2 * KX, p[1] + q[1] - 2 * KZ
            f.poly([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], 3.3, q[1]), (p[0], 3.3, p[1])], (mx, 0, mz))
        for i in range(8):
            p, q = oct_[i], oct_[(i + 1) % 8]
            f.poly([(p[0], 3.3, p[1]), (q[0], 3.3, q[1]), (KX, 5.9, KZ)], (0, 1, 0))
        low = ring[::2] + ([] if len(ring) % 2 else [ring[-1]])
        for (xa, ya), (xb, yb) in zip(low, low[1:]):
            f.poly([(xa, ya, GN - 0.5), (xa, ya, GS + 0.9), (xb, yb, GS + 0.9), (xb, yb, GN - 0.5)], (0, 1, 0))
        for z, look in ((GS, 1), (GN, -1)):
            f.poly([(GX0, 0, z), (GX1, 0, z)] + [(x, y, z) for x, y in low[::-1]], (0, 0, look), proud=0.5)
        f.box(GX0, GX1, 0, SPRING, GN, GS, "ew")
        f.box(10.2, 11.0, 0, 12.5, -11.9, -9.7, "nsew")
        f.box(7.0, E, 0, 3.8, -12.0, N, "nwu")
    b.unflicker = True
    b.finish(notes, tints={"wall": "#dcb77e"}, shots=(("front", 328, 18, 0.92), ("back", 156, 20, 0.92)), middle=(0.0, 2.5, 0.0), far=far,
             eyes=((1.0, 1.7, 14.5, 0), (-6.0, 1.7, 0.0, 270), (-19.8, 1.7, -2.2, 60), (-27.5, 1.6, 5.4, 215), (14.0, 1.7, -8.4, 215), (3.0, 1.7, 8.8, 20)))


if __name__ == "__main__":
    build()
