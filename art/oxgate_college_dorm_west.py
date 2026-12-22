"""Oxgate's second college: the hall of residence by the gate, west (`oxgate_college_dorm_west`).

16 x 60 m, four storeys, 1966, put up in one summer. Concrete floors show as bands with buff
brick between, and each room has one window with a coloured panel under it; the builder shifted
the windows from floor to floor so it would not look like a filing cabinet. The ground floor
opens at the south end into a glass common room under the rooms above. The way in is on the
east, beside the stair; a steel fire stair climbs the north end outside.

Game axes (x east, y up, z south), zero at the middle of the footprint on the ground. The glass
common room is the front (+Z); the door people use is on +X. The walls, stairs and furniture are
`Hall`'s, in the main hall's script, painted
by art/lib/oc_college.py: one image outside, one inside, and nothing made behind a locked door.

    python3 build.py oxgate_college_dorm_west      (run from the art folder)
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

NAME = "oxgate_college_dorm_west"
COLOURS = {k: MAIN[k] for k in ("buff_brick", "buff_dark", "concrete", "glass", "roof", "plaster", "ceiling", "lino", "iron", "lamp", "sign_panel", "wood", "hedge")}
COLOURS.update({
    "aluminium": ("#b4bab9", 0.4),
    "panel_a": ("#c9a545", 0.6),         # three colours of panel, all faded towards each other
    "panel_b": ("#5d8791", 0.6),
    "panel_c": ("#d8d3c4", 0.6),
    "door": ("#5c6f4a", 0.6),
    "mattress": ("#cfd2cf", 0.9),
    "blanket_a": ("#8b3f3a", 0.9),
    "blanket_b": ("#3f5a86", 0.9),
    "blanket_c": ("#7a7f45", 0.9),
    "seat": ("#a3532f", 0.8),
    "white_goods": ("#e6e6e0", 0.4),
    "baize": ("#2f6f4e", 0.9),
    "paving": ("#aaa598", 0.95),
    "flag": ("#a63a34", 0.8),
})
PANELS = ("panel_a", "panel_c", "panel_b", "panel_c", "panel_b", "panel_a", "panel_c")
BLANKETS = ("blanket_a", "blanket_c", "blanket_b", "blanket_b", "blanket_a")

F = [0.04, 3.3, 6.3, 9.3]
RF, PAR = 12.3, 12.75
T = 0.3
WX, EX, N, S = -7.7, 6.4, -26.6, 29.6
C0, C1 = -1.7, 0.2                        # the corridor's walls
ST0, ST1 = 4.6, 8.0                       # the stair, on the east side
CR = 14.4                                 # the common room begins here
WEST = [N, -23.0, -19.5, -15.8, -12.3, -8.8, -5.2, -1.6, 2.0, 5.5, 9.2, CR, 18.2, 21.7, 25.6, S]
EAST = [N, -22.8, -19.2, -15.6, -11.7, -8.2, -4.0, 0.3, ST0]
EAST_UP = [ST1, 11.4, CR, 18.6, 22.0, 25.8, S]


def locked(k, i, west):
    """Is this room's door shut? About one in three on the ground floor, half of them above:
    whoever lives there is out. A shut room is empty, and no one can see that it is."""
    if (west and i == 6) or (not west and i == 3) or (k, i) == (0, 0):
        return False                       # the washrooms, the kitchens, the laundry
    return (i * 7 + k * 5 + (0 if west else 3)) % 11 < (4 if k == 0 else 6)


def outside(b):
    b.box(((WX + EX) / 2, (F[0] - 1.5) / 2, (N + S) / 2), (EX - WX, F[0] + 1.5, S - N), "concrete", solid=True, faces={"top": "lino"})
    b.look.update(frame="aluminium", sill=None, head=None)
    west, east = [], []
    for k, y in enumerate(F):
        for i, (a, c) in enumerate(zip(WEST, WEST[1:])):
            if k == 0 and a >= CR - 0.1:
                continue
            m = (a + c) / 2 + (0.55 if (i + k) % 2 else -0.5) * (0.6 if k == 2 else 1.0)
            w = 1.9 if (i + 2 * k) % 5 else 2.5
            if (k, i) == (0, 0):                              # the laundry: a louvre and a high window
                west.append(win(m, 2.2, y + 1.8, y + 2.6, bars=1, rails=0))
                continue
            west.append(win(m, w, y + 1.0, y + 2.62, bars=1, rails=0) + (dict(panel=(PANELS[(i * 2 + k * 3) % 7], 0.74), runs=0.1, kind="room"),))
        for i, (a, c) in enumerate(list(zip(EAST, EAST[1:])) + (list(zip(EAST_UP, EAST_UP[1:])) if k else [])):
            m = (a + c) / 2 + (0.5 if (i + k) % 2 else -0.45)
            w = 1.9 if (i + k) % 4 else 2.4
            east.append(win(m, w, y + 1.0, y + 2.62, bars=1, rails=0) + (dict(panel=(PANELS[(i * 3 + k * 2 + 1) % 7], 0.74), runs=0.1, kind="room"),))
    b.face("z", WX + T / 2, -1, N, CR, F[0], PAR, "buff_brick", [o for o in west if o[0] < CR], thick=T)
    b.face("z", WX + T / 2, -1, CR, S, F[1] - 0.3, PAR, "buff_brick", [o for o in west if o[0] > CR], thick=T)
    e = EX - T / 2
    b.face("z", e, 1, N, ST0, F[0], PAR, "buff_brick", [o for o in east if o[0] < ST0], thick=T)
    b.face("z", e, 1, ST1, CR, F[0], PAR, "buff_brick", [o for o in east if ST1 < o[0] < CR] + [door(10.4, 1.9, F[0], 2.5), win(13.0, 1.4, 0.5, 2.5, bars=0, rails=1)], thick=T)
    b.face("z", e, 1, CR, S, F[1] - 0.3, PAR, "buff_brick", [o for o in east if o[0] > CR], thick=T)
    # south end: blank but for the corridor's windows and a stripe three colours wide
    b.face("x", S - T / 2, 1, WX + T, EX - T, F[1] - 0.3, PAR, "buff_brick", [win(-0.75, 1.1, y + 0.4, y + 2.5, bars=0) for y in F[1:]], thick=T)
    for x, w, m in ((2.6, 0.9, "panel_b"), (3.65, 1.2, "panel_a"), (4.7, 0.5, "panel_c")):
        b.box((x, 7.9, S + 0.04), (w, 8.4, 0.08), m)
    # north end: a door a floor to the fire stair
    b.face("x", N + T / 2, -1, WX + T, EX - T, F[0], PAR, "buff_brick", [door(-0.75, 1.2, y, y + 2.2, "door", 1) for y in F] + [win(-5.4, 1.1, F[2] + 1.0, F[2] + 2.62, bars=0, rails=0)], thick=T)
    # the floors' edges, the roof's edge
    for y in F[1:]:
        for x, s in ((WX, -1), (EX, 1)):
            for a, c in (((N, S),) if s < 0 else ((N, ST0 - 0.1), (ST1 + 0.1, S))):
                b.box((x + s * 0.04, y - 0.12, (a + c) / 2), (0.16, 0.3, c - a), "concrete")
        b.box(((WX + EX) / 2, y - 0.12, S + 0.04), (EX - WX + 0.24, 0.3, 0.16), "concrete")
        b.box(((WX + EX) / 2, y - 0.12, N - 0.04), (EX - WX + 0.24, 0.3, 0.16), "concrete")
    b.ring(WX, EX, N, S, PAR, PAR + 0.14, 0.1, "concrete", thick=T)
    # the glass common room, set in under the rooms on slab columns
    gx0, gx1, gz = WX + 1.3, EX - 1.1, S - 1.7
    b.face("x", gz, 1, gx0 - 0.1, gx1 + 0.1, F[0], F[1] - 0.25, "aluminium",
           [win(-4.1, 4.2, 0.4, 2.8, bars=2, rails=0), door(-0.6, 1.9, F[0], 2.5), win(2.9, 4.2, 0.4, 2.8, bars=2, rails=0)], thick=0.2, inner=None)
    b.face("z", gx0, -1, CR, gz - 0.1, F[0], F[1] - 0.25, "aluminium", [win(21.1, 12.4, 0.4, 2.8, bars=7, rails=0)], thick=0.2, inner=None)
    b.face("z", gx1, 1, CR, gz - 0.1, F[0], F[1] - 0.25, "aluminium", [win(18.0, 6.0, 0.4, 2.8, bars=3, rails=0), win(24.9, 4.2, 0.4, 2.8, bars=2, rails=0)], thick=0.2, inner=None)
    for z in (15.6, 20.4, 25.0, 29.1):
        for x in (WX + 0.2, EX - 0.2):
            b.box((x, 0.9, z), (0.36, 4.2, 0.9), "concrete", solid=True)
    b.wall("x", CR - 0.08, WX + T, EX - T, F[1] - 0.25, "buff_brick", gaps=[(-0.75, 1.7, F[0], 2.4)], thick=0.16, bottom=F[0])
    # what the students have done to it: two coolers, a flag, a shelf of herbs
    b.box((WX - 0.2, F[2] + 1.25, -13.4), (0.5, 0.42, 0.7), "white_goods")
    b.box((WX - 0.2, F[1] + 1.25, 7.8), (0.5, 0.42, 0.7), "white_goods")
    b.box((EX + 0.03, F[3] + 1.8, -13.2), (0.05, 1.0, 1.5), "flag")

    # the stair's own bay, brick to above the roof with one long window
    bx = 7.6
    b.box(((EX + bx) / 2, (F[0] - 1.5) / 2, (ST0 + ST1) / 2), (bx - EX, F[0] + 1.5, ST1 - ST0), "concrete", solid=True, faces={"top": "lino"})
    b.face("z", bx - T / 2, 1, ST0, ST1, F[0], 14.6, "buff_dark", [win(6.1, 1.1, 1.6, 13.2, bars=0, rails=9)], thick=T)
    for z, s in ((ST0 + T / 2, -1), (ST1 - T / 2, 1)):
        b.face("x", z, s, EX, bx - T, F[0], 14.6, "buff_dark", thick=T)
        b.face("x", z, s, C1, EX, PAR - 0.5, 14.6, "buff_dark", thick=T)
    b.face("z", C1 + T / 2, -1, ST0 + T, ST1 - T, RF, 14.6, "buff_dark", [door(6.4, 1.1, RF, RF + 2.1, "shut", 1)], thick=T)
    b.box(((C1 + bx) / 2, 14.68, (ST0 + ST1) / 2), (bx - C1 + 0.3, 0.24, ST1 - ST0 + 0.3), "concrete", solid=True)
    # the porch
    b.box((EX + 0.75, 2.78, 10.9), (1.5, 0.2, 5.2), "concrete", solid=True)
    b.box((EX + 1.35, 1.3, 13.2), (0.12, 2.8, 0.12), "iron", solid=True)
    b.box((EX + 1.52, 2.85, 10.6), (0.06, 0.5, 3.2), "sign_panel")


def fire_stair(b):
    """Steel, outside the north end: a landing a floor, two flights between."""
    x0, z0, z1 = -0.05, -29.8, N - 0.12
    for y, up in zip(F, F[1:]):
        half = (up - y) / 2 * 1.5
        b.dogleg("x", z0, z1, x0, 1, y, up, "iron", land=1.2, well=0.3, up_first="lo", steps=False)
        wide = (z1 - z0 - 0.3) / 2
        b.fire_flight(x0, x0 + half, z0, z0 + wide, y, (y + up) / 2, "iron")
        b.fire_flight(x0 + half, x0, z1 - wide, z1, (y + up) / 2, up, "iron")
        for z in (z0 + 0.03, z1 - 0.03):
            if z < -29:
                b.rail((x0, z), (x0 + half, z), y, y1=(y + up) / 2, gap=1.6)
        b.rail((x0 + half, z0 + 0.03), (x0 + half + 1.2, z0 + 0.03), (y + up) / 2)
        b.rail((x0 + half + 1.17, z0), (x0 + half + 1.17, z1), (y + up) / 2)
    for y in F[1:]:
        b.box((x0 - 0.95, y - 0.05, (z0 + z1) / 2), (1.9, 0.1, z1 - z0), "iron", solid=True)
        b.rail((x0 - 1.87, z0 + 0.03), (x0 - 1.87, z1), y)
        b.rail((x0 - 1.87, z0 + 0.03), (x0, z0 + 0.03), y)
    b.rail((x0, z0 + 0.03), (x0, z0 + 1.2), F[3])
    for x, z in ((x0 - 1.87, z0 + 0.03), (x0 + 3.65, z0 + 0.03), (x0 + 3.65, z1 - 0.05), (x0 - 0.02, z0 + 0.03)):
        b.box((x, 4.6, z), (0.14, 10.4 if x > 1 else 10.6, 0.14), "iron", solid=True)
    b.slab([(-3.4, -30.0), (5.0, -30.0), (5.0, N), (-3.4, N)], -0.1, 0.03, "paving")


def inside(b):
    # the main stair and the floors
    x0 = C1 + 0.7
    for y, up in zip(F, F[1:]):
        b.dogleg("x", ST0 + T, ST1 - T, x0, 1, y, up, "concrete", land=1.25, well=0.3)
    hole = (x0, 6.9, ST0 + T, ST1 - T)
    for y in F[1:]:
        b.floor(WX + T, EX - T, N + T, S - T, y, "lino", holes=[hole], thick=0.24)
    b.floor(WX + T, EX - T, N + T, S - T, RF, "roof", holes=[(C1, EX, ST0, ST1)], thick=0.24)
    b.rail((x0 - 0.04, ST0 + T), (x0 - 0.04, 6.3), F[3])

    for k, y in enumerate(F):
        top = (F[k + 1] if k < 3 else RF) - 0.24
        end = CR - 0.16 if k == 0 else S - T
        # west side
        cuts = [z for z in WEST if N < z < end]
        for z in cuts:
            b.wall("x", z, WX + T, C0, top, "plaster", bottom=y, thick=0.12)
        rooms = list(zip([N] + cuts, cuts + [end]))
        sides = [(C0, rooms, 1)]
        # east side: rooms, the stair, then rooms again (on the ground, the lobby)
        ecuts = EAST[1:-1] + [ST0 + 0.15] + ([z for z in EAST_UP if z < end] if k else [])
        for z in ecuts:
            if z not in (ST1,):
                b.wall("x", z, C1, EX - T, top, "plaster", bottom=y, thick=0.12)
        b.wall("x", ST1 - 0.15, C1, EX - T, top, "plaster", bottom=y, thick=0.12)
        erooms = list(zip(EAST, EAST[1:])) + (list(zip(EAST_UP, EAST_UP[1:])) if k else [])
        sides.append((C1, erooms, -1))
        for x, rs, s in sides:
            gaps = []
            for i, (a, c) in enumerate(rs):
                d = a + 0.85 if (i + k) % 2 else min(c, end) - 0.85
                shut = locked(k, i, s > 0)
                gaps.append((d, 1.0, y, y + 2.15) + (("shut",) if shut else ()))
                if shut:
                    b.box((x, y + 1.07, d), (0.06, 2.13, 0.98), "door", solid=True, seen=False)
                    continue
                if i % 3 != 1:
                    b.box((x - s * 0.5, y + 1.05, d + (0.47 if (i + k) % 2 else -0.47)), (0.95, 2.08, 0.05), "door", faces={"front": "door_in", "back": "door_in"})
                furnish(b, x, a, c, y, s, i, k, d)
            if x == C1:
                gaps.append((6.3, 2.6, y, y + 2.45))
                if k == 0:
                    gaps.append((11.2, 4.4, y, y + 2.45))
            b.wall("z", x, N + T, end, top, "plaster", gaps=gaps, bottom=y, thick=0.12)
        b.lights([(-0.75, z) for z in ((-22.0, -11.0, 0.0, 10.0) if k == 0 else (-22.0, -10.0, 2.0, 13.0, 24.0))], top, 0.25, 1.2)
    # the lobby: letter boxes, a board, the desk where you sign visitors in
    b.box((3.4, 1.2, 8.12), (3.0, 1.0, 0.3), "aluminium", faces={"front": "pigeonholes", "back": "pigeonholes"})
    b.box((2.4, 0.6, 13.6), (2.6, 1.1, 0.6), "wood", solid=True)
    b.box((C1 + 0.1, 1.6, 13.7), (0.05, 0.9, 0.9), "notices")
    # the common room
    b.table(-4.4, 18.0, 1.5, 2.8, F[0], top="baize", leg="wood", high=0.85)
    for x, z in ((2.0, 24.6), (4.0, 22.4)):
        b.box((x, 0.27, z), (2.1, 0.46, 0.9) if x < 3 else (0.9, 0.46, 2.1), "seat", solid=True)
        b.box((x, 0.68, z + 0.38) if x < 3 else (x + 0.38, 0.68, z), (2.1, 0.5, 0.16) if x < 3 else (0.16, 0.5, 2.1), "seat")
    b.table(2.0, 22.4, 1.3, 0.8, F[0], high=0.42)
    b.box((-0.9, 1.2, 20.4), (0.3, 0.8, 1.4), "iron", faces={"left": "screen"})                        # the television, on its post
    b.box((-0.9, 0.42, 20.4), (0.4, 0.8, 0.9), "wood", solid=True)
    for x, z in ((-4.8, 23.6), (-3.2, 26.2)):
        b.table(x, z, 1.1, 1.1, F[0])
        b.chair(x - 0.85, z, F[0], "+x", "seat")
        b.chair(x + 0.85, z, F[0], "-x", "seat")
    b.box((4.4, 0.97, 15.0), (1.1, 1.86, 0.8), "panel_b", solid=True, faces={"front": "machine", "back": "machine"})         # the drinks machine
    b.lights([(-3.6, 18.0), (2.4, 24.0), (-3.6, 25.0)], F[1] - 0.24, 0.5, 1.6)


def furnish(b, x, a, c, y, s, i, k, d):
    """One room: two beds along its walls, a desk under the window, or what else is there."""
    west = s > 0
    out = WX + T if west else EX - T            # the window wall
    if west and k == 0 and i == 0:              # the laundry
        for z in (a + 0.9, a + 1.75, a + 2.6):
            b.box((out + 0.4, y + 0.46, z), (0.7, 0.9, 0.75), "white_goods", solid=True, faces={"left": "washer"})
        b.table(C0 - 1.2, a + 0.9, 1.6, 0.7, y, top="white_goods")
        return
    if west and i == 6:                         # the washroom, one a floor
        for z in (a + 1.2, a + 2.4):
            b.box((out + 0.9, y + 1.0, z), (1.7, 1.9, 0.06), "white_goods", solid=True)
        b.box((C0 - 1.8, y + 0.8, a + 0.32), (2.4, 0.16, 0.44), "white_goods")
        return
    if not west and i == 3 and k in (1, 3):     # a kitchen on two of the floors
        b.box((out - 0.4, y + 0.46, (a + c) / 2), (0.64, 0.9, c - a - 0.4), "wood", solid=True, faces={"right": "cupboards", "top": "worktop"})
        b.box((out - 1.8, y + 0.92, c - 0.45), (0.8, 1.8, 0.7), "white_goods", solid=True)
        b.table(C1 + 2.4, a + 1.5, 1.2, 0.8, y)
        return
    bx = out + s * 1.35
    zs = ((a + 0.65, i + k),) if (i * 3 + k) % 4 == 0 else ((a + 0.65, i + k), (c - 0.65, i + 2 * k + 1))
    for z, n in zs:
        q = BLANKETS[n % 5][-1]                              # the pillow end is at the window
        b.box((bx, y + 0.27, z), (1.95, 0.52, 0.92), "wood", solid=True, seen=False)
        b.box((bx, y + 0.29, z), (1.95, 0.56, 0.92), "wood", faces={"top": "bed_" + q + ("" if west else "~"), "front": "side_" + q + ("" if west else "~"), "back": "side_" + q + ("~" if west else ""), ("right" if west else "left"): "none"})
    if len(zs) == 1:
        b.table(out + s * 0.4, c - 1.0, 0.65, 1.4, y)
        b.chair(out + s * 1.1, c - 1.0, y, "-x" if west else "+x")
    else:
        zd = c - 0.3 if d < (a + c) / 2 else a + 0.3    # the wardrobe, on the side away from the door
        b.box((x - s * 0.8, y + 0.95, zd), (1.1, 1.9, 0.46), "wood", solid=True, faces={"front": "wardrobe", "back": "wardrobe", "top": "none"})


def roof_and_grounds(b):
    b.box((-3.4, RF + 0.9, -12.0), (3.0, 1.8, 4.2), "buff_dark", solid=True)
    b.box((-3.4, RF + 1.85, -12.0), (3.2, 0.14, 4.4), "concrete")
    b.drum((3.4, -20.0), [(RF, 0.9), (RF + 1.6, 0.9), (RF + 1.9, 0.3)], 10, "aluminium", solid_r=0.8)
    for z in (-6.0, 17.6, 24.0):
        b.box((2.6, RF + 0.4, z), (0.5, 0.8, 0.5), "iron")
    b.box((-5.6, RF + 1.9, 22.0), (0.06, 3.8, 0.06), "iron")
    for y, w in ((3.6, 1.6), (3.2, 2.2), (2.7, 1.2)):
        b.box((-5.6, RF + y, 22.0), (w, 0.04, 0.04), "iron")
    b.slab([(EX, 8.2), (8.0, 8.2), (8.0, 30.0), (WX, 30.0), (WX, 27.8), (EX, 27.8)], -0.1, 0.03, "paving")
    b.bike_rack(7.2, 18.6, 9, along="z")
    b.box((7.2, 0.4, -10.6), (0.9, 0.85, 21.0), "hedge", solid=True)
    b.bench(7.3, 24.6, 2.0, along="z")


def build():
    paint = {"treads": cl.treads(), "pigeonholes": cl.pigeonholes(), "screen": cl.screen(), "washer": cl.washers(), "cupboards": cl.cupboards("#b98f5a"), "worktop": cl.worktop(), "wardrobe": cl.wardrobe("#a87f4d"),
             "machine": cl.machine("#5d8791"), "notices": cl.notices(), "door_in": cl.flush_door("#5c6f4a"), "door_out": cl.leaf("#5c6f4a")}
    for k in "abc":
        paint["bed_" + k], paint["side_" + k] = cl.bed(COLOURS["blanket_" + k][0]), cl.bedside(COLOURS["blanket_" + k][0])
    b = Painted(NAME, COLOURS, "buff_brick", seed=66, paint=paint, window="hall",
                indoors=[(WX + 0.1, EX - 0.1, N + 0.1, CR, -0.1, RF), (WX + 0.1, EX - 0.1, CR, S - 0.1, F[1] - 0.2, RF),
                         (WX + 1.3, EX - 1.1, CR - 0.1, S - 1.7, -0.1, F[1] - 0.2), (C1 + 0.1, 7.5, ST0 + 0.1, ST1 - 0.1, -0.1, 14.5)])
    for part in (outside, fire_stair, inside, roof_and_grounds):
        part(b)
    b.finish("Oxgate's second college, the hall of residence by the gate, west. 16 x 60 m, four storeys, 1966: buff brick between "
             "concrete floor bands, a window with a coloured panel under it for every room, shifted from floor to floor; parapet 12.9 m, stair "
             "bay 14.8 m. Ways in: a 1.9 m door on +X beside the stair, a 1.9 m door in the glass common room at the south end (+Z), and the "
             "north doors to a steel fire stair outside. About a hundred rooms with 1.0 m doors, a few shut on each floor; a "
             "laundry, washrooms, two kitchens. Stairs drawn as steps, solid as ramps. Blank sign boards (sign_panel).",
             middle=(0.0, 5.5, 0.0), shots=(("front", 40, 18), ("back", 226, 20)))


if __name__ == "__main__":
    build()
