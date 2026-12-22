"""Oxgate's second college: the hall of residence by the gate, north (`oxgate_college_dorm_north`).

50 x 16 m, four storeys, 2006. By then the college wanted parents to like it: two floors of the
old buff brick, two of boards above, a pitched roof, one broad gabled bay well to the west and a
glass stair at the east corner that stands clear above the eaves. The path from the gate was
there first, so the hall is cut through by it, two storeys high, off the middle; the lobby looks
into the passage.

Game axes (x east, y up, z south), front +Z, zero at the middle of the footprint on the
ground. The walls, stairs and furniture are `Hall`'s, in the main hall's script.

    python3 build.py oxgate_college_dorm_north      (run from the art folder)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_college as cl
from oc_college import Painted
from oxgate_college_main_hall import COLOURS as MAIN, door, win

NAME = "oxgate_college_dorm_north"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "limestone", "concrete", "glass", "plaster", "ceiling", "iron", "lamp", "sign_panel", "wood", "hedge")}
COLOURS.update({
    "boards": ("#9aa39a", 0.8),          # fibre-cement boards on the upper floors
    "boards_red": ("#93503a", 0.8),      # and on the bay
    "white_sash": ("#e8e6de", 0.5),
    "shingle": ("#5a544c", 0.95),
    "soffit": ("#b08a56", 0.7),          # the passage's ceiling
    "door": ("#2f5560", 0.5),
    "carpet": ("#6a6f7a", 0.95),
    "mattress": ("#dcdcd6", 0.9),
    "blanket_a": ("#3f5a86", 0.9),
    "blanket_b": ("#a5793a", 0.9),
    "blanket_c": ("#7a3f56", 0.9),
    "seat": ("#5f7d57", 0.8),
    "white_goods": ("#e6e6e0", 0.4),
    "paving": ("#b0a48f", 0.95),
    "bark": ("#5c4a38", 0.95),
    "leaves": ("#8a6b3a", 0.95),
})
BLANKETS = ("blanket_a", "blanket_c", "blanket_b", "blanket_a", "blanket_b")

F = [0.04, 3.4, 6.5, 9.6]
EV = 12.7                                 # the eaves
T = 0.3
W, E, N, S = -24.4, 19.6, -6.8, 5.6
C0, C1 = -1.1, 0.6                        # the corridor's walls
BX0, BX1, BS = -18.8, -10.0, 7.2          # the bay
PX0, PX1 = 5.2, 9.0                       # the passage
TE, TN, TS, TOP = 24.8, -1.6, 7.6, 15.6   # the glass stair
SW = (1.5, 4.9)                           # the west stair, x
SE_ = (21.1, 24.4)                        # the east stair, x
FRONT = [W, -21.7, BX0, -14.2, BX1, -6.3, -2.7, 1.2, PX0, PX1, 12.6, 16.2, E]
BACK = [W, -20.6, -16.8, -13.0, -8.9, -5.0, -1.4, SW[0] - 0.15, PX0, PX1, 12.8, 16.4, E]


def windows(cuts, floors, skip=(), shift=0):
    ops = []
    for k in floors:
        for i, (a, c) in enumerate(zip(cuts, cuts[1:])):
            if (k, i) in skip or (k, i) in ((0, 8), (1, 8)) and cuts[i] == PX0:
                continue
            m = (a + c) / 2 + (0.3 if (i + shift) % 2 else -0.2)
            w = min(c - a - 1.0, (2.3, 1.5, 2.3, 1.9)[(i + shift) % 4])
            ops.append((k, i, win(m, w, F[k] + 0.85, F[k] + 2.6, bars=1 if w > 1.6 else 0, rails=1 if k < 2 else 0) + (dict(kind="room", runs=0.35),)))
    return ops


def outside(b):
    b.look.update(frame="white_sash", sill="limestone", head="limestone")
    for x0, x1, z0, z1 in ((W, PX0, N, S), (PX1, E, N, S), (BX0, BX1, S, BS), (E, TE, TN, TS)):
        b.box(((x0 + x1) / 2, (F[0] - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, F[0] + 1.5, z1 - z0), "limestone", solid=True, faces={"top": "carpet"})
    mid = F[2] - 0.3
    front = windows(FRONT, range(4), skip={(0, 5), (0, 6), (0, 7), (1, 7), (0, 9), (0, 10), (0, 11)})
    low = [o for k, i, o in front if k < 2 and i not in (2, 3)]
    high = [o for k, i, o in front if k > 1 and i not in (2, 3)]
    west_low = [o for o in low if o[0] < PX0] + [door(1.3, 2.2, F[0], 2.6), win(-1.6, 2.6, 0.5, 2.7, bars=1, rails=0), win(-4.9, 2.4, 0.5, 2.7, bars=1, rails=0), win(2.6, 3.4, F[1] + 0.4, F[1] + 2.7, bars=2, rails=0)]
    z = S - T / 2
    b.face("x", z, 1, W, BX0, F[0], mid, "buff_brick", [o for o in west_low if o[0] < BX0], thick=T)
    b.face("x", z, 1, BX1, PX0, F[0], mid, "buff_brick", [o for o in west_low if o[0] > BX1], thick=T)
    b.face("x", z, 1, PX1, E, F[0], mid, "buff_brick", [o for o in low if o[0] > PX1] + [win(11.6, 3.2, 0.5, 2.7, bars=2, rails=0), win(16.6, 4.2, 0.5, 2.7, bars=3, rails=0)], thick=T)
    b.look.update(sill=None, head=None)
    b.face("x", z, 1, W, BX0, mid, EV, "boards", [o for o in high if o[0] < BX0], thick=T)
    b.face("x", z, 1, BX1, E, mid, EV, "boards", [o for o in high if o[0] > BX1], thick=T)
    # the bay, red boards over brick, up into its own gable
    b.look.update(sill="limestone", head="limestone")
    bz = BS - T / 2
    b.face("x", bz, 1, BX0, BX1, F[0], mid, "buff_brick", [win(-16.6, 2.6, y + 0.85, y + 2.6, bars=1) for y in F[:2]] + [win(-12.4, 1.7, y + 0.85, y + 2.6) for y in F[:2]], thick=T)
    b.look.update(sill=None, head=None)
    b.face("x", bz, 1, BX0, BX1, mid, EV, "boards_red", [win(-16.2, 2.6, y + 0.85, y + 2.6, bars=1, rails=0) for y in F[2:]] + [win(-11.9, 1.7, y + 0.4, y + 2.6, bars=1, rails=0) for y in F[2:]], thick=T)
    for x, s in ((BX0 + T / 2, -1), (BX1 - T / 2, 1)):
        b.face("z", x, s, S, BS - T, F[0], mid, "buff_brick", thick=T)
        b.face("z", x, s, S, BS - T, mid, EV, "boards_red", thick=T)
    # the back
    back = windows(BACK, range(4), skip={(0, 6), (0, 7), (1, 7), (2, 7), (3, 7)}, shift=1)
    z = N + T / 2
    b.look.update(sill="limestone", head="limestone")
    b.face("x", z, -1, W, PX0, F[0], mid, "buff_brick", [o for k, i, o in back if k < 2 and o[0] < PX0] + [door(-0.2, 1.2, F[0], 2.3, "door", 1)], thick=T)
    b.face("x", z, -1, PX1, E, F[0], mid, "buff_brick", [o for k, i, o in back if k < 2 and o[0] > PX1], thick=T)
    b.look.update(sill=None, head=None)
    b.face("x", z, -1, W, E, mid, EV, "boards", [o for k, i, o in back if k > 1] + [win(3.3, 1.2, 7.8, 11.6, bars=0, rails=3) + (dict(kind="stair"),)], thick=T)
    # the ends
    b.look.update(sill="limestone", head="limestone")
    b.face("z", W + T / 2, -1, N + T, S - T, F[0], mid, "buff_brick", [win(-0.25, 1.1, F[1] + 0.5, F[1] + 2.6, bars=0), door(-0.25, 1.2, F[0], 2.3, "door", 1), win(3.6, 1.1, F[0] + 0.85, F[0] + 2.6, bars=0)], thick=T)
    b.look.update(sill=None, head=None)
    b.face("z", W + T / 2, -1, N + T, S - T, mid, EV, "boards", [win(-0.25, 1.1, y + 0.5, y + 2.6, bars=0) for y in F[2:]] + [win(-4.4, 1.5, F[3] + 0.85, F[3] + 2.6, bars=1, rails=0)], thick=T)
    b.face("z", E - T / 2, 1, N + T, TN + 0.3, F[0], mid, "buff_brick", thick=T)
    b.face("z", E - T / 2, 1, N + T, TN + 0.3, mid, EV, "boards", [win(-4.6, 1.5, F[2] + 0.85, F[2] + 2.6, bars=1, rails=0)], thick=T)
    b.wall("z", E - T / 2, TN + 0.3, S - T, EV, "boards", gaps=[(-0.25, 1.5, y, y + 2.4) for y in F], bottom=F[0], thick=T)
    # bands where the brick stops, and corner boards over it
    for x0, x1 in ((W, BX0), (BX1, E)):
        b.box(((x0 + x1) / 2, mid, S + 0.05), (x1 - x0, 0.3, 0.14), "limestone")
    b.box(((BX0 + BX1) / 2, mid, BS + 0.05), (BX1 - BX0 + 0.2, 0.3, 0.14), "limestone")
    b.box(((W + E) / 2, mid, N - 0.05), (E - W + 0.2, 0.3, 0.14), "limestone")
    b.box((W - 0.05, mid, (N + S) / 2), (0.14, 0.3, S - N), "limestone")
    for x, z in ((W, S), (W, N), (E, N), (BX0, BS), (BX1, BS)):
        b.box((x, (mid + EV) / 2, z), (0.22, EV - mid, 0.22), "white_sash")
    for x, y in ((-8.35, F[2]), (14.2, F[2]), (-11.9, F[3]), (18.2, F[3])):   # rails across some of the low windows
        zz = BS if x == -11.9 else S
        for dy in (0.95, 0.5):
            b.box((x, y + 0.45 + dy, zz + 0.12), (2.3, 0.05, 0.05), "iron")
        for dx in (-1.1, 1.1):
            b.box((x + dx, y + 0.95, zz + 0.12), (0.05, 1.0, 0.05), "iron")


def passage(b):
    top = F[2] - 0.3
    b.look.update(frame="iron", sill=None, head=None)
    b.face("z", PX0 - T / 2, 1, N + T, S - T, F[0], top, "buff_brick",
           [door(3.4, 1.8, F[0], 2.5), win(1.4, 1.4, 0.5, 2.7, bars=0, rails=0), win(-0.25, 1.2, F[1] + 0.5, F[1] + 2.6, bars=0, rails=0)], thick=T)
    b.face("z", PX1 + T / 2, -1, N + T, S - T, F[0], top, "buff_brick",
           [door(-0.25, 1.3, F[0], 2.4, "door", 1), win(3.0, 3.2, 0.5, 2.7, bars=2, rails=0), win(-0.25, 1.2, F[1] + 0.5, F[1] + 2.6, bars=0, rails=0)], thick=T)
    b.box(((PX0 + PX1) / 2, top - 0.08, (N + S) / 2), (PX1 - PX0, 0.16, S - N - 0.1), "soffit", solid=True)
    for z, s in ((S, 1), (N, -1)):
        b.box(((PX0 + PX1) / 2, top - 0.3, z + s * 0.02), (PX1 - PX0 + 0.8, 0.6, 0.24), "limestone")
    b.box(((PX0 + PX1) / 2, top - 0.28, S + 0.16), (3.0, 0.4, 0.06), "sign_panel")
    b.slab([(PX0, N - 1.2), (PX1, N - 1.2), (PX1, 8.0), (PX0, 8.0)], -0.12, 0.035, "paving")
    b.hit(((PX0 + PX1) / 2, -0.04, 0.0), (PX1 - PX0, 0.14, 14.0))
    b.lights([((PX0 + PX1) / 2, -4.0), ((PX0 + PX1) / 2, 2.4)], top - 0.16, 0.3, 0.9)
    b.bench(PX1 - 0.4, -4.6, 2.0, along="z", y=0.03, seat="soffit")


def glass_stair(b):
    b.look.update(frame="white_sash", sill=None, head=None)
    t = 0.24
    b.face("x", TS - t / 2, 1, E, TE, F[0], TOP, "boards_red", [(win(22.7, 3.6, 0.6, 15.0, bars=2, rails=8) + (dict(kind="stair"),))], thick=t)
    b.face("z", TE - t / 2, 1, TN, TS - t, F[0], TOP, "boards_red", [(win(5.0, 4.2, 3.0, 15.0, bars=2, rails=7) + (dict(kind="stair"),)), door(0.1, 1.6, F[0], 2.5), (win(0.1, 1.6, F[1] + 0.5, F[1] + 2.6, bars=0, rails=0) + (dict(kind="stair"),)), (win(0.1, 1.6, F[2] + 0.5, F[2] + 2.6, bars=0, rails=0) + (dict(kind="stair"),)), (win(0.1, 1.6, F[3] + 0.5, F[3] + 2.6, bars=0, rails=0) + (dict(kind="stair"),))], thick=t)
    b.face("x", TN + t / 2, -1, E, TE - t, F[0], TOP, "boards_red", thick=t)
    b.face("z", E + t / 2, -1, S - T, TS - t, F[0], TOP, "boards_red", thick=t)
    b.face("z", E + t / 2, -1, TN + t, S - T, EV, TOP, "boards_red", thick=t)
    b.hip(E - 0.6, TE + 0.4, TN - 0.6, TS + 0.4, TOP, 1.1, 0.8, 5.6, "shingle", dz=-0.7)
    for y, up in zip(F, F[1:]):
        b.dogleg("z", SE_[0], SE_[1], 1.9, 1, y, up, "concrete", land=1.3, up_first="hi")
    b.rail(((SE_[0] + SE_[1]) / 2, 1.86), (SE_[1], 1.86), F[3])
    for y in F[1:]:
        b.floor(E, TE - t, TN + t, TS - t, y, "carpet", holes=[(SE_[0], SE_[1], 1.9, TS), (E, SE_[0], 1.9, TS)], thick=0.24)
        b.rail((E + 0.1, 1.86), (SE_[0], 1.86), y, material="white_sash")
    b.box((TE + 0.02, 2.75, 0.1), (0.5, 0.14, 2.6), "concrete")


def locked(k, i, front):
    """Is this room's door shut? About half are: a shut room is empty inside.
    The kitchens and the laundry are never locked."""
    if not front and (i == 4 or (i == 9 and k == 0)):
        return False
    return (i * 5 + k * 4 + (0 if front else 2)) % 9 < 4


def inside(b):
    for y, up in zip(F, F[1:]):
        b.dogleg("z", SW[0], SW[1], C0 - 0.2, -1, y, up, "concrete", land=1.3, up_first="lo")
    hole = (SW[0], SW[1], -5.2, C0 - 0.2)
    cutout = (PX0 - 0.15, PX1 + 0.15, N, S)
    for k, y in enumerate(F[1:], 1):
        b.floor(W + T, E - T, N + T, S - T, y, "carpet", holes=[hole, cutout] if k == 1 else [hole], thick=0.24)
        b.floor(BX0 + T, BX1 - T, S - T, BS - T, y, "carpet", thick=0.24)
    b.floor(W + 0.06, E - 0.06, N + 0.06, S - 0.06, EV, "ceiling", thick=0.24)
    b.floor(BX0 + 0.06, BX1 - 0.06, S - 0.06, BS - 0.06, EV, "ceiling", thick=0.24)
    b.rail((SW[0], C0 - 0.16), ((SW[0] + SW[1]) / 2, C0 - 0.16), F[3])
    for k, y in enumerate(F):
        top = (F[k + 1] if k < 3 else EV) - 0.24
        ground = k == 0
        for cuts, x_out, zc, s, front in ((FRONT, S, C1, 1, True), (BACK, N, C0, -1, False)):
            gaps = []
            far = x_out - s * T
            for i, (a, c) in enumerate(zip(cuts, cuts[1:])):
                if a == PX0 and k < 2:
                    continue
                if not front and i == 7:                                   # the stair
                    gaps.append((SW[0] + 1.7, 3.0, y, y + 2.45))
                    continue
                if ground and front and (5 <= i <= 7 or i >= 9):          # the lobby; the study room
                    if i in (6, 9):
                        gaps.append(((a + c) / 2, 2.6, y, y + 2.45))
                    continue
                if ground and not front and i == 6:                        # the way out at the back
                    gaps.append(((a + c) / 2, 1.3, y, y + 2.3))
                    continue
                d = a + 0.8 if (i + k) % 2 else c - 0.8
                shut = locked(k, i, front)
                gaps.append((d, 1.0, y, y + 2.15) + (("shut",) if shut else ()))
                if shut:
                    b.box((d, y + 1.07, zc), (0.98, 2.13, 0.06), "door", solid=True, seen=False)
                    continue
                b.box((d + (0.47 if (i + k) % 2 else -0.47), y + 1.05, zc + s * 0.5), (0.05, 2.08, 0.95), "door", faces={"left": "door_in", "right": "door_in"})
                room(b, a, c, y, far, zc, s, i, k, d)
            for x0, x1 in (((W + T, PX0 - T), (PX1 + T, E - T)) if k < 2 else ((W + T, E - T),)):
                b.wall("x", zc, x0, x1, top, "plaster", gaps=[g for g in gaps if x0 < g[0] < x1], bottom=y, thick=0.12)
            for i, x in enumerate(cuts[1:-1], 1):
                if (k < 2 and x in (PX0, PX1)) or (ground and front and (6 <= i <= 7 or i > 9)):
                    continue
                z0, z1 = (zc, far) if s > 0 else (far, zc)
                if front and i == 3:
                    z1 = BS - T
                b.wall("z", x, z0, z1, top, "plaster", bottom=y, thick=0.12)
        spots = [(-20.0, -0.25), (-9.0, -0.25), (2.0, -0.25), (14.0, -0.25)]
        b.lights(spots, top, 1.2, 0.25)
    # the lobby: a desk, letter boxes, a sofa towards the passage
    b.box((-3.6, 0.6, 2.4), (0.7, 1.12, 2.4), "wood", solid=True)
    b.box((-3.6, 1.2, 2.4), (0.85, 0.06, 2.55), "limestone")
    b.box((-6.2, 1.2, 1.6), (0.1, 1.2, 1.5), "iron", faces={"left": "pigeonholes", "right": "pigeonholes"})
    b.box((3.9, 0.27, 4.6), (1.9, 0.46, 0.9), "seat", solid=True)
    b.box((3.9, 0.68, 4.98), (1.9, 0.5, 0.16), "seat")
    b.table(-5.6, 4.4, 1.0, 1.0, F[0])
    # the study room, east of the passage
    for x in (11.4, 14.6, 17.6):
        b.table(x, 3.0, 1.9, 1.1, F[0], top="limestone")
        for dx, dz, f in ((-0.45, -0.85, "+z"), (0.5, 0.88, "-z")):
            b.chair(x + dx, 3.0 + dz, F[0], f, "seat")
    b.box((19.1, 1.5, 3.2), (0.08, 1.2, 2.4), "sign_panel", faces={"right": "notices"})


def room(b, a, c, y, far, zc, s, i, k, d):
    """One room of the plan: beds, desk, cupboard; the laundry and the shared kitchens."""
    left = d > (a + c) / 2                        # the door is at the high end: furnish from the low one
    e = a if left else c
    t = 1 if left else -1
    if s < 0 and i == 9 and k == 0:               # the laundry
        for n in range(4):
            b.box((a + 0.7 + 0.78 * n, y + 0.46, far + 0.4), (0.74, 0.9, 0.7), "white_goods", solid=True, faces={"front": "washer"})
        return
    if s < 0 and i == 4:                          # a kitchen on every floor
        b.box(((a + c) / 2, y + 0.46, far + 0.36), (c - a - 0.3, 0.9, 0.62), "wood", solid=True, faces={"front": "cupboards", "top": "worktop"})
        b.box((e + t * 0.5, y + 0.92, far + 1.2), (0.75, 1.8, 0.75), "white_goods", solid=True)
        b.table((a + c) / 2, -3.4, 1.5, 0.9, y)
        if k in (0, 3):
            b.chair((a + c) / 2 - 0.3, -2.6, y, "-z", "seat")
        return
    bx = e + t * 0.62
    zb = far - s * 1.25
    q, w, r = BLANKETS[(i + 2 * k) % 5][-1], "~" if s > 0 else "", "" if s > 0 else "~"      # the pillow is at the window
    b.box((bx, y + 0.27, zb), (0.95, 0.52, 2.0), "wood", solid=True, seen=False)
    b.box((bx, y + 0.29, zb), (0.95, 0.56, 2.0), "wood", faces={"top": "bed_" + q + w, "left": "side_" + q + r, "right": "side_" + q + w, "front" if s > 0 else "back": "none"})
    o = a + c - bx
    b.table(o, far - s * 0.95, 0.65, 1.4, y)
    b.chair(o - (0.75 if left else -0.75), far - s * 0.95, y, "+x" if left else "-x", "seat")
    b.box((e + t * 0.36, y + 1.0, zc + s * 1.0), (0.6, 1.95, 1.3), "wood", solid=True, faces={"left": "wardrobe", "right": "wardrobe", "top": "none"})


def roofs(b):
    zc = (N + S) / 2
    b.gable((( W + E) / 2 - 0.05, EV + 0.02, zc), (E - W + 0.7, S - N + 1.3), 3.7, "shingle", ends="boards")
    b.gable(((BX0 + BX1) / 2, EV + 0.03, 3.45), (BX1 - BX0 + 1.0, 8.5), 3.1, "shingle", ridge="z", ends="boards_red")
    xm = (BX0 + BX1) / 2                                    # white boards up the edges of the two gables
    for s in (-1, 1):
        b.beam((xm + s * 4.95, EV - 0.02, 7.74), (xm, EV + 3.06, 7.74), 0.12, 0.26, "white_sash")
        b.beam((W - 0.42, EV - 0.04, zc + s * 6.9), (W - 0.42, EV + 3.64, zc), 0.12, 0.26, "white_sash")
    b.box((xm, EV + 0.06, 7.74), (9.6, 0.24, 0.1), "white_sash")
    b.box((W - 0.42, EV + 0.06, zc), (0.1, 0.24, 13.4), "white_sash")
    b.box(((BX0 + BX1) / 2 - 0.3, EV + 1.2, BS + 0.54), (1.3, 1.1, 0.12), "iron", faces={"front": "vent"})       # a vent in the gable
    b.gable((13.4, EV + 0.9, -4.7), (3.2, 4.4), 1.0, "shingle", ridge="z", ends="boards")      # two dormers at the back, not a pair
    b.box((13.4, EV + 0.5, -4.7), (2.8, 0.82, 4.2), "boards", solid=True)
    b.box((13.4, EV + 0.62, -6.83), (1.7, 0.5, 0.06), "glass")
    b.box((-15.4, EV + 0.95, -4.6), (6.4, 1.5, 4.2), "boards", solid=True)
    b.box((-15.4, EV + 1.76, -4.6), (6.8, 0.14, 4.6), "shingle", solid=True)
    b.box((-15.4, EV + 1.0, -6.72), (5.2, 0.8, 0.06), "glass")
    b.box((-3.0, EV + 3.0, 0.6), (1.3, 2.4, 1.0), "buff_brick", solid=True)
    b.box((-3.0, EV + 4.26, 0.6), (1.5, 0.14, 1.2), "limestone")
    for x in (2.6, 8.4):
        b.box((x, EV + 2.6, -2.6), (0.4, 1.4, 0.4), "iron")
    for z, x0, x1 in ((S + 0.62, W - 0.3, BX0 - 0.6), (S + 0.62, BX1 + 0.6, E - 0.6), (N - 0.62, W - 0.3, E + 0.2)):   # gutters
        b.box(((x0 + x1) / 2, EV - 0.02, z), (x1 - x0, 0.16, 0.16), "white_sash")
    for x, z in ((BX1 + 0.3, S + 0.1), (PX1 + 0.5, S + 0.1), (W + 0.4, S + 0.1)):
        b.box((x, EV / 2, z), (0.12, EV, 0.12), "white_sash")


def grounds(b):
    b.box((1.3, 3.05, S + 0.95), (3.8, 0.2, 1.9), "white_sash", solid=True)
    for x in (-0.4, 3.0):
        b.box((x, 1.5, S + 1.7), (0.3, 3.0, 0.3), "limestone", solid=True)
    b.box((1.3, 3.4, S + 1.86), (2.8, 0.44, 0.08), "sign_panel")
    b.slab([(-1.4, S), (PX0, S), (PX0, 8.0), (-1.4, 8.0)], -0.12, 0.035, "paving")
    b.slab([(PX1, 6.4), (E, 6.4), (E, 8.0), (PX1, 8.0)], -0.12, 0.035, "paving")
    b.box((13.6, 0.35, S + 0.42), (8.4, 0.75, 0.7), "hedge", solid=True)
    b.box((-5.8, 0.3, S + 0.9), (6.6, 0.65, 1.2), "hedge", solid=True)
    b.box((-22.0, 0.4, S + 0.6), (4.4, 0.85, 0.9), "hedge", solid=True)
    b.bike_rack(-19.6, N - 0.75, 8)
    b.box((14.8, 0.6, N - 0.7), (2.6, 1.2, 1.0), "door", solid=True)               # the bins
    b.drum((-8.6, 7.1), [(0.0, 0.11), (2.0, 0.08)], 5, "bark", solid_r=0.1)
    b.drum((-8.6, 7.1), [(1.6, 0.35), (2.7, 0.9), (4.7, 0.0)], 5, "leaves")


def build():
    paint = {"washer": cl.washers(), "cupboards": cl.cupboards("#b98f5a"), "worktop": cl.worktop(), "wardrobe": cl.wardrobe("#a87f4d"),
             "notices": cl.notices(), "vent": cl.vent(COLOURS["white_sash"][0]), "pigeonholes": cl.pigeonholes(), "door_in": cl.flush_door("#3f6a76"), "door_out": cl.leaf("#2f5560")}
    for k in "abc":
        paint["bed_" + k], paint["side_" + k] = cl.bed(COLOURS["blanket_" + k][0]), cl.bedside(COLOURS["blanket_" + k][0])
    e, mid = 0.1, F[2] - 0.3
    b = Painted(NAME, COLOURS, "buff_brick", seed=6, paint=paint, window="hall",
                indoors=[(W + e, PX0 - e, N + e, S - e, -0.1, EV), (PX1 + e, E - e, N + e, S - e, -0.1, EV), (PX0 - 0.2, PX1 + 0.2, N + e, S - e, mid, EV),
                         (BX0 + e, BX1 - e, S - 0.2, BS - e, -0.1, EV), (E - 0.2, TE - e, TN + e, TS - e, -0.1, TOP)])
    for part in (outside, passage, glass_stair, inside, roofs, grounds):
        part(b)
    b.finish("Oxgate's second college, the hall of residence by the gate, north. 50 x 16 m, four storeys, 2006: two floors of buff "
             "brick, two of boards, a shingled roof to 16.4 m, a gabled bay on the west, a glass stair 16.7 m high on the east corner. A "
             "3.8 m passage two storeys high runs through it from front to back, off the middle; the lobby opens on it. Ways in: 2.2 m front "
             "door (+Z), a 1.8 and a 1.3 m door in the passage, the glass stair, the west end and the back. Two stairs (drawn as steps, solid "
             "as ramps); about half the rooms' doors are shut. Blank sign boards (sign_panel).",
             middle=(0.0, 7.0, 0.0), shots=(("front", 28, 15), ("back", 212, 17)), zoom=1.1)


if __name__ == "__main__":
    build()
