"""Oxgate north side: Mill School (`oxgate_mill_school`), the oldest of the city's schools.

1894, when the mill paid for it: plum-brown brick on a rock-faced stone base, round-arched
windows upstairs, a steep slate roof with dormers where a room needed one, and a bell tower
that stands left of the middle with the front door in its foot. A turret bay holds the
infants' corner on the west. The long low hall on the east was added in 1924 in a lighter
brick: gym in the morning, lunchroom at noon, with the cereal works' three free hoppers
along its wall. Buses pull up under the iron canopy in front; the yard is behind.

Both floors are walkable: the front door, a hall, one stair of two flights lit by the tall
window at the back, a passage to the yard, eight classrooms, the office, the washrooms.

Game axes (x east, y up, z south), front +Z, zero in the middle of the lot (66 x 34 m).

    python3 build.py oxgate_mill_school      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
from oxgate_mill_church_hall import T, door, face, finish, floor, footing, loft, pad, rail, sheet, stair, table, wall, window


# --- what a school is furnished with (used by the other schools too) --------------------------

def arch_head(b, along, at, out, gap, mat, ring, t=T, steps=6, wide=0.24):
    """Round the top of a wall's gap: the two corners filled in, a ring of stones outside."""
    u, w, s, h = gap
    r = w / 2
    cy = h - r
    arc = [(math.cos(math.pi * i / steps), math.sin(math.pi * i / steps)) for i in range(steps + 1)]

    def ends(pts):
        return [[(x, y, at + d) if along == "x" else (at + d, y, x) for x, y in pts] for d in (-t / 2, t / 2)]
    half = steps // 2
    right = [(u + r * c, cy + r * q) for c, q in arc[:half + 1]] + [(u + r, h)]
    left = [(u + r * c, cy + r * q) for c, q in arc[half:]] + [(u - r, h)]
    loft(b, *ends(right), mat, solid=False)
    loft(b, *ends(left), mat)
    # the ring of stones: one shape cut to the curve
    band = [(u + (r + wide) * c, cy + (r + wide) * q) for c, q in arc] + [(u + r * c, cy + r * q) for c, q in arc[::-1]]
    loft(b, *[[(x, y, at + out * d) if along == "x" else (at + out * d, y, x) for x, y in band] for d in (t / 2 - 0.03, t / 2 + 0.08)], ring)


def desk(b, x, y, z, way, m, top="desk", seat="chair", leg="iron", w=0.7):
    """A pupil's desk with its chair, looking `way`."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
    across = (w, 0.5) if dz else (0.5, w)
    b.box((x, y + 0.69, z), (across[0], 0.06, across[1]), m[top])
    b.box((x + dx * 0.16, y + 0.33, z + dz * 0.16), (across[0] * 0.8 if dz else 0.06, 0.66, across[1] * 0.8 if dx else 0.06), m[leg])
    sx, sz = x - dx * 0.55, z - dz * 0.55
    b.box((sx, y + 0.42, sz), (0.38, 0.05, 0.38), m[seat])
    b.box((sx - dx * 0.18, y + 0.42, sz - dz * 0.18), (0.05 if dx else 0.36, 0.78, 0.05 if dz else 0.36), m[seat])
    b.hit((x, y + 0.36, z), (across[0], 0.72, across[1]))


def seat_at(b, x, y, z, way, m, seat="chair", leg="iron"):
    """A chair on a floor at y, looking `way`. Not solid."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
    b.box((x, y + 0.44, z), (0.42, 0.05, 0.42), m[seat])
    b.box((x - dx * 0.2, y + 0.66, z - dz * 0.2), (0.04 if dx else 0.4, 0.42, 0.04 if dz else 0.4), m[seat])
    b.box((x, y + 0.21, z), (0.28, 0.42, 0.28), m[leg])


def classroom(b, rect, y, board, m, cols, rows, skip=(), first=2.7, pitch=1.45, board_mat="slate_board", off=0.0, **k):
    """Desks in rows looking at a board on the "n", "s", "e" or "w" wall; the teacher's desk to
    one side of it. skip: (column, row) places with no desk. off: moves the rows sideways."""
    x0, x1, z0, z1 = rect
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[board]
    across = (x1 - x0) if dz else (z1 - z0)
    ca = (x0 + x1) / 2 if dz else (z0 + z1) / 2
    wallp = {"n": z0, "s": z1, "e": x1, "w": x0}[board]
    sign = dz or dx

    def at(a, d):                     # a across the room, d back from the board
        return (a, wallp - sign * d) if dz else (wallp - sign * d, a)

    def flat(a, d, yy, wa, h, wd, mat, solid=False):
        x, z = at(a, d)
        b.box((x, yy, z), (wa, h, wd) if dz else (wd, h, wa), mat, solid=solid)
    bw = min(across * 0.55, 5.0)
    flat(ca - 0.2, 0.04, y + 1.6, bw, 1.15, 0.05, m[board_mat])
    flat(ca - 0.2, 0.09, y + 1.0, bw + 0.1, 0.05, 0.14, m["wood"])
    flat(ca + across * 0.28, 1.25, y + 0.38, 1.4, 0.76, 0.7, m["wood"], solid=True)
    x, z = at(ca + across * 0.28, 0.6)
    seat_at(b, x, y, z, {"n": "s", "s": "n", "e": "w", "w": "e"}[board], m)
    span = across - 2.4
    for i in range(cols):
        for j in range(rows):
            if (i, j) in skip:
                continue
            a = ca + off + (span * (i / (cols - 1) - 0.5) if cols > 1 else 0.0)
            x, z = at(a, first + j * pitch)
            desk(b, x, y, z, board, m, **k)


def hoop(b, x, z, way, m, board="sign_panel", h=3.05, wall_=True):
    """A basketball hoop on a wall (or on a post), looking `way`."""
    dx, dz = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[way]
    b.box((x, h + 0.35, z), (0.06 if dx else 1.8, 1.05, 0.06 if dz else 1.8), m[board])
    b.box((x + dx * 0.05, h + 0.25, z + dz * 0.05), (0.04 if dx else 0.6, 0.45, 0.04 if dz else 0.6), m["iron"])
    cx, cz = x + dx * 0.4, z + dz * 0.4
    pts = [(cx + 0.23 * math.cos(math.tau * i / 8), cz + 0.23 * math.sin(math.tau * i / 8)) for i in range(8)]
    for i in range(8):
        p, q = pts[i], pts[(i + 1) % 8]
        b.beam((p[0], h, p[1]), (q[0], h, q[1]), 0.03, 0.03, m["hoop"])
    if wall_:
        b.beam((x, h + 0.3, z), (x - dx * 0.7, h + 0.6, z - dz * 0.7), 0.1, 0.1, m["iron"])
    else:
        b.box((x - dx * 0.8, h / 2, z - dz * 0.8), (0.16, h, 0.16), m["iron"], solid=True)
        b.beam((x - dx * 0.8, h - 0.1, z - dz * 0.8), (x, h + 0.35, z), 0.12, 0.12, m["iron"])


def flagpole(b, x, z, h, m):
    b.seen.lathe(bl((x, 0, z))[:2], [(0.0, 0.35), (0.25, 0.3), (0.26, 0.07), (h, 0.04)], 6, m["steel"])
    b.box((x, h + 0.05, z), (0.16, 0.16, 0.16), m["gilt"])
    b.hit((x, h / 2, z), (0.16, h, 0.16))
    loft(b, [(x + 0.05, h - 0.2, z), (x + 1.7, h - 0.45, z + 0.25), (x + 1.65, h - 1.45, z + 0.25), (x + 0.05, h - 1.2, z)],
         [(x + 0.05, h - 0.2, z + 0.03), (x + 1.7, h - 0.45, z + 0.28), (x + 1.65, h - 1.45, z + 0.28), (x + 0.05, h - 1.2, z + 0.03)], m["flag"])


def bicycle(b, x, z, m, paint):
    """A child's bicycle standing north-south."""
    for s in (-0.42, 0.42):
        b.seen.disc(bl((x, 0.3, z + s)), 0.3, 0.04, m["iron"], axis="x", sides=9)
    b.beam((x, 0.3, z - 0.42), (x, 0.68, z + 0.05), 0.04, 0.04, m[paint])
    b.beam((x, 0.68, z + 0.3), (x, 0.3, z - 0.02), 0.04, 0.04, m[paint])
    b.beam((x, 0.64, z - 0.2), (x, 0.7, z + 0.3), 0.04, 0.04, m[paint])
    b.beam((x, 0.3, z + 0.42), (x, 0.85, z + 0.28), 0.04, 0.04, m[paint])
    b.box((x, 0.86, z + 0.28), (0.44, 0.04, 0.05), m["iron"])
    b.box((x, 0.74, z - 0.22), (0.12, 0.05, 0.22), m["iron"])


def washroom(b, x0, x1, z, y, n, m, way="s", tile="tile"):
    """A row of n stalls against the wall at z, opening `way` ("n" or "s")."""
    k = 1 if way == "s" else -1
    w = (x1 - x0) / n
    for i in range(n + 1):
        b.box((x0 + w * i, y + 1.05, z + k * 0.7), (0.05, 1.7, 1.4), m["stall"], solid=True)
    for i in range(n):
        b.box((x0 + w * (i + 0.5), y + 0.22, z + k * 0.45), (0.36, 0.44, 0.55), m[tile])
        b.box((x0 + w * (i + 0.5), y + 0.65, z + k * 0.12), (0.44, 0.5, 0.2), m[tile])


# --- Mill School ------------------------------------------------------------------------------

NAME = "oxgate_mill_school"
COLOURS = {
    "brick": ("#6b3f3a", 0.9),        # plum-brown brick
    "brick_b": ("#a0664a", 0.9),      # the 1924 hall's
    "stone": ("#a79c88", 0.95),       # rock-faced limestone, gone grey
    "trim": ("#c9bfa8", 0.85),        # sills, arches, copings
    "slate": ("#474c58", 0.85),
    "copper": ("#6fa08c", 0.7),       # ridges, the tower's finial
    "frame": ("#27443a", 0.6),        # deep green sashes
    "glass": ("#7f9fa8", 0.2),
    "stained": ("#c79a45", 0.25),     # the landing window's border
    "door": ("#5b3a22", 0.55),
    "floor": ("#9a7146", 0.65),
    "hall_floor": ("#7f786c", 0.6),   # worn stone in the hall
    "gym_floor": ("#c0925a", 0.5),
    "plaster": ("#e4dcc6", 0.9),
    "dado": ("#6f8070", 0.7),         # green tongue-and-groove, to the elbow
    "wood": ("#7d5633", 0.7),
    "desk": ("#a77a48", 0.6),
    "chair": ("#8a5f38", 0.65),
    "slate_board": ("#2b3330", 0.8),
    "iron": ("#2a2d30", 0.6),
    "steel": ("#aab0b2", 0.35),
    "tile": ("#dcdcd2", 0.5),
    "stall": ("#7b8c84", 0.6),
    "hoop": ("#c8552b", 0.5),
    "gilt": ("#c9a24a", 0.35),
    "clock": ("#f1ead6", 0.5),
    "flag": ("#b23a33", 0.8),
    "cereal": ("#d8a23c", 0.7),
    "cereal_b": ("#b5532f", 0.7),
    "cereal_c": ("#7fa65a", 0.7),
    "asphalt": ("#4a4b4d", 0.95),
    "paving": ("#97928a", 0.95),
    "paint_line": ("#e3d36b", 0.7),
    "lamp": ("#f6e7b0", 0.3),
    "bin": ("#35543f", 0.6),
    "sign_panel": ("#efe8d6", 0.5),
}

W, E, N, S = -24.0, 12.0, -9.0, 9.0          # the old school
F1, EAVE = 4.4, 8.8                          # the upper floor, the eaves
RIDGE = 15.2
TX0, TX1, TZ1 = -10.0, -4.0, 14.0            # the tower
HX1, HN, HS = 30.0, -12.0, 5.0               # the 1924 hall
HE, HR = 5.4, 10.0                           # its eaves and ridge


def partition(b, along, at, a, c, y0, y1, m, gaps=(), dado=True):
    """An inside wall with green boards to the elbow."""
    full = [(u, w, y0, y0 + 2.2) for u, w in gaps]
    if dado:
        wall(b, along, at, a, c, y0 + 1.15, m["dado"], full, bottom=y0, t=0.18)
        wall(b, along, at, a, c, y1, m["plaster"], full, bottom=y0 + 1.15, t=0.16)
    else:
        wall(b, along, at, a, c, y1, m["plaster"], full, bottom=y0, t=0.16)


def dormer(b, x, z_face, out, w, y0, y1, m, deep=4.0):
    """A gabled dormer whose face stands at z_face, running back into the roof."""
    zc = z_face - out * deep / 2
    b.box((x, (y0 + y1) / 2, zc), (w + 0.4, y1 - y0, deep), m["slate"])
    b.box((x, (y0 + y1) / 2, z_face + out * 0.02), (w + 0.36, y1 - y0, 0.06), m["trim"])
    b.box((x, (y0 + y1) / 2, z_face + out * 0.06), (w, y1 - y0 - 0.3, 0.05), m["glass"])
    b.box((x, (y0 + y1) / 2, z_face + out * 0.09), (0.07, y1 - y0 - 0.3, 0.05), m["frame"])
    b.box((x, (y0 + y1) / 2 + 0.1, z_face + out * 0.09), (w, 0.07, 0.05), m["frame"])
    b.gable((x, y1, zc + out * 0.15), (w + 0.9, deep + 0.3), (w + 0.9) * 0.55, m["slate"], ridge="z", ends=m["trim"], solid=False)


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]
    tm = (TX0 + TX1) / 2

    # --- the ground: floors, the forecourt, the yard ---
    pad(b, W, E, N, -1.5, m["floor"])
    pad(b, W, E, -1.5, 1.5, m["hall_floor"])
    pad(b, W, TX0, 1.5, S, m["floor"])
    pad(b, TX0, TX1, 1.5, TZ1, m["hall_floor"])
    pad(b, TX1, E, 1.5, S, m["floor"])
    pad(b, E, HX1, HN, HS, m["gym_floor"])
    footing(b, W, E, N, S, m["stone"], out=0.12)
    footing(b, TX0, TX1, S, TZ1, m["stone"], out=0.12)
    footing(b, E, HX1, HN, HS, m["stone"])
    pad(b, TX0 - 0.6, TX1 + 0.6, TZ1, 16.8, m["paving"])
    pad(b, TX1 + 0.6, 13.6, 12.2, 16.8, m["paving"])
    pad(b, -29.6, TX0 - 0.6, 14.6, 16.8, m["paving"])
    pad(b, -17.0, 28.0, -16.9, HN - 0.0, m["asphalt"])
    pad(b, -17.0, E, HN, N, m["asphalt"])

    # --- the old school's walls ---
    gw = lambda us, w=1.4: [(u, w, 1.1, 3.6) for u in us]
    uw = lambda us, w=1.4: [(u, w, 5.4, 8.1) for u in us]
    front_g = gw((-21.6, -19.9, -18.2, -16.5)) + gw((-12.9, -11.4), 1.0) + gw((-2.2, -0.5, 1.2)) + gw((5.2, 6.9, 8.6, 10.3))
    front_u = uw((-22.0, -20.3)) + uw((-17.2, -15.5, -13.8)) + uw((-11.5,), 1.1) + uw((-2.4, -0.7, 1.0)) + uw((5.0,), 1.0) + uw((7.6, 9.3))
    inner = [(tm, 2.4, 0.0, 3.0), (tm, 1.4, F1, F1 + 2.3)]                   # through to the tower
    back_g = gw((-21.9, -20.2, -18.5, -16.8)) + [(-13.2, 0.9, 2.3, 3.5), (-10.8, 0.9, 2.3, 3.5)] + gw((-3.3, -1.6, 0.1, 1.8)) + gw((7.0, 8.7, 10.4))
    back_u = uw((-21.6, -19.9, -18.2)) + uw((-15.0, -13.3, -11.6)) + uw((-3.0, -1.3, 0.4)) + uw((4.6,), 1.0) + uw((8.0, 9.7))
    stairwin = (-7.0, 2.6, 3.4, 7.6)
    yard_door = (4.2, 1.3, 0.0, 2.4)
    west_g = [(0.0, 1.5, 1.1, 3.6), (-6.3, 1.3, 1.1, 3.6), (-4.0, 1.3, 1.1, 3.6)]
    west_u = [(0.0, 1.5, 5.4, 8.1), (-6.0, 1.4, 5.4, 8.1)]
    bay_gaps = [(4.5, 4.2, 0.0, 3.7), (4.5, 4.2, F1, 8.1)]
    east_all = [(7.0, 1.4, 1.1, 3.6), (0.0, 1.5, 5.9, 8.1), (0.0, 1.8, 0.0, 2.6)]
    for along, at, a, c, out, gaps in (("x", S - T / 2, W, E, 1, front_g + front_u + inner), ("x", N + T / 2, W, E, -1, back_g + back_u + [stairwin, yard_door]),
                                       ("z", W + T / 2, N, S, -1, west_g + west_u + bay_gaps), ("z", E - T / 2, N, S, 1, east_all)):
        low = [g for g in gaps if g[2] < 1.0]
        wall(b, along, at + out * 0.05, a, c, 1.0, m["stone"], low, t=T + 0.1, line=m["dado"], out=out)
        panes = [g for g in gaps if g not in bay_gaps and g not in inner and g[2] > 0.0]
        wall(b, along, at, a, c, EAVE, m["brick"], [(u, w, max(s, 1.0), h) for u, w, s, h in gaps], bottom=1.0, line=m["plaster"], out=out, glazed=panes)
        put = face(b, along, at, out)
        mid, long = (a + c) / 2, c - a
        put(mid, 4.35, T / 2 + 0.03, (long + 0.1, 0.24, 0.1), m["trim"])
        put(mid, 8.55, T / 2 + 0.06, (long + 0.2, 0.34, 0.2), m["trim"])
        for g in gaps:
            if g not in panes:
                continue
            if g == stairwin:
                window(b, along, at, out, g, m, cols=3, rows=5, sill="trim", head=None, solid=False)
                arch_head(b, along, at, out, g, m["brick"], m["trim"], wide=0.3)
                put(-7.0, 4.0, 0.03, (2.4, 0.5, 0.05), m["stained"])
            elif g[2] > 5.0:
                window(b, along, at, out, g, m, cols=2 if g[1] > 1.2 else 1, rows=2, sill="trim", head=None, solid=False)
                arch_head(b, along, at, out, g, m["brick"], m["trim"], wide=0.2)
            else:
                window(b, along, at, out, g, m, cols=2 if g[1] > 0.95 else 1, rows=2 if g[3] - g[2] > 1.5 else 1, sill="trim", head="trim", solid=False)
    door(b, "x", N + T / 2, -1, yard_door, m)
    sheet(b, [(3.0, 2.95, N), (5.4, 2.95, N), (5.4, 2.65, N - 1.5), (3.0, 2.65, N - 1.5)], 0.08, m["slate"], solid=False)
    for x in (3.1, 5.3):
        b.beam((x, 2.6, N - 1.4), (x, 1.9, N), 0.06, 0.06, m["iron"])

    # --- the infants' bay on the west: three sides of an octagon, two storeys, its own cap ---
    bay = [(W, 2.1), (W - 2.3, 3.2), (W - 2.3, 5.8), (W, 6.9)]

    def side(p, q, y0, y1, mat, thick=0.3, solid=True, inset=0.0):
        dx, dz = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dz)
        nx, nz = dz / length, -dx / length            # towards the room (east)
        if nx < 0:
            nx, nz = -nx, -nz
        r0 = [(p[0] + nx * inset, p[1] + nz * inset), (q[0] + nx * inset, q[1] + nz * inset)]
        r1 = [(x + nx * thick, z + nz * thick) for x, z in r0]
        ring = [r0[0], r0[1], r1[1], r1[0]]
        loft(b, [(x, y0, z) for x, z in ring], [(x, y1, z) for x, z in ring], mat, solid=solid)
    for p, q in zip(bay, bay[1:]):
        side(p, q, 0.0, 1.0, m["stone"], 0.36)
        side(p, q, 1.0, 3.5, m["glass"], 0.05, inset=0.12)
        side(p, q, 3.5, 5.4, m["brick"])
        side(p, q, 4.23, 4.47, m["trim"], 0.1, solid=False, inset=-0.08)
        side(p, q, 5.4, 8.0, m["glass"], 0.05, inset=0.12)
        side(p, q, 8.0, 8.9, m["brick"])
        side(p, q, 0.95, 1.1, m["trim"], 0.4, solid=False, inset=-0.06)
        side(p, q, 5.3, 5.42, m["trim"], 0.36, solid=False, inset=-0.06)
        for y in (2.75, 7.2):
            side(p, q, y, y + 0.08, m["frame"], 0.1, solid=False, inset=0.09)
        mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        for y0, y1 in ((1.0, 3.5), (5.4, 8.0)):
            b.box((mx + 0.12, (y0 + y1) / 2, mz), (0.1, y1 - y0, 0.1), m["frame"])
    for x, z in ((W - 2.12, 3.35), (W - 2.12, 5.65), (W + 0.02, 2.3), (W + 0.02, 6.7)):
        b.box((x, 4.45, z), (0.34, 8.9, 0.34), m["brick"], solid=True)
    out_bay = [(W, 1.6), (W - 2.75, 2.95), (W - 2.75, 6.05), (W, 7.4)]
    for p, q in zip(out_bay, out_bay[1:]):
        sheet(b, [(p[0], 8.95, p[1]), (q[0], 8.95, q[1]), (W + 0.6, 12.6, 4.5)], 0.12, m["slate"], solid=False)
    b.slab(bay, 0.0, 0.04, m["floor"], solid=True)
    b.slab(bay, F1 - 0.25, F1, m["floor"], solid=True)
    b.slab(bay, EAVE - 0.2, EAVE, m["plaster"], solid=True)

    # --- floors and ceilings ---
    hole = (-8.9, -5.1, N + T, -2.7)
    floor(b, (W + T, E - T, N + T, S - T), F1, m["floor"], [hole], under=m["plaster"])
    floor(b, (W + 0.1, E - 0.1, N + 0.1, S - 0.1), EAVE, m["plaster"], thick=0.2)
    floor(b, (TX0 + 0.3, TX1 - 0.3, S - T, TZ1 - 0.3), F1, m["floor"], under=m["plaster"])
    floor(b, (TX0 + 0.2, TX1 - 0.2, S - 0.1, TZ1 - 0.2), EAVE, m["plaster"], thick=0.2)

    # --- the slate roof ---
    o = 0.6
    xa, xb = -16.6, 4.4                      # the ridge's ends
    ye = EAVE - 0.05
    c = [(W - o, ye, N - o), (E + o, ye, N - o), (E + o, ye, S + o), (W - o, ye, S + o)]
    ra, rb = (xa, RIDGE, 0.0), (xb, RIDGE, 0.0)
    for pts in ([c[3], c[2], rb, ra], [c[1], c[0], ra, rb], [c[2], c[1], rb], [c[0], c[3], ra]):
        sheet(b, pts, 0.16, m["slate"], under=m["trim"])
    b.beam(ra, rb, 0.3, 0.2, m["copper"])
    for p, q in ((c[3], ra), (c[0], ra), (c[1], rb), (c[2], rb)):
        b.beam(p, q, 0.22, 0.12, m["copper"])
    dormer(b, -18.2, 6.6, 1, 2.6, 10.4, 12.2, m)
    dormer(b, 1.9, 6.9, 1, 1.4, 10.2, 11.7, m)
    dormer(b, 6.4, 6.9, 1, 1.4, 10.2, 11.7, m)
    dormer(b, -11.0, -6.8, -1, 1.5, 10.2, 11.7, m)
    dormer(b, -1.4, -6.4, -1, 3.0, 10.5, 12.0, m)
    for x, z, h in ((-22.0, -3.6, 15.0), (8.3, -3.0, 16.6), (10.0, 4.0, 14.2)):
        b.box((x, h - 2.6, z), (1.1, 5.2, 0.8), m["brick"])
        b.box((x, h - 0.5, z), (1.3, 0.3, 1.0), m["trim"])
        b.box((x, h + 0.1, z), (0.5, 0.35, 0.4), m["brick_b"])

    # --- the tower ---
    tt = 0.45
    arch = (tm, 2.8, 0.0, 3.9)
    pair = [(tm - 0.95, 1.3, 5.5, 8.0), (tm + 0.95, 1.3, 5.5, 8.0)]
    slit = [(tm + 1.1, 0.7, 9.6, 11.4)]
    bell = [(tm, 2.6, 13.6, 16.2)]
    zt = TZ1 - tt / 2
    wall(b, "x", zt, TX0, TX1, 1.0, m["stone"], [arch], t=tt + 0.12, line=m["dado"], out=1)
    wall(b, "x", zt, TX0, TX1, 16.6, m["brick"], [(tm, 2.8, 1.0, 3.9)] + pair + slit + bell, bottom=1.0, t=tt, line=m["plaster"], out=1)
    arch_head(b, "x", zt, 1, arch, m["brick"], m["trim"], t=tt, steps=8, wide=0.55)
    for g in pair:
        window(b, "x", zt, 1, g, m, sill="trim", head=None, t=tt)
        arch_head(b, "x", zt, 1, g, m["brick"], m["trim"], t=tt, wide=0.22)
    window(b, "x", zt, 1, slit[0], m, cols=1, rows=1, sill="trim", head="trim", t=tt)
    arch_head(b, "x", zt, 1, bell[0], m["brick"], m["trim"], t=tt, wide=0.3)
    for x, out in ((TX0 + tt / 2, -1), (TX1 - tt / 2, 1)):
        gaps = [(11.6, 1.0, 1.4, 3.2), (11.6, 1.3, 5.5, 8.0)] if out < 0 else [(12.0, 1.0, 1.4, 3.2), (10.9, 1.3, 5.5, 8.0)]
        wall(b, "z", x, S - T, TZ1, 1.0, m["stone"], t=tt + 0.12, line=m["dado"], out=out)
        wall(b, "z", x, 8.0, TZ1, 16.6, m["brick"], [(11.0, 2.6, 13.6, 16.2)], bottom=EAVE - 0.4, t=tt)
        wall(b, "z", x, S - T, TZ1, EAVE - 0.4, m["brick"], gaps, bottom=1.0, t=tt, line=m["plaster"], out=out)
        window(b, "z", x, out, gaps[0], m, cols=1, rows=2, sill="trim", head="trim", t=tt)
        window(b, "z", x, out, gaps[1], m, sill="trim", head=None, t=tt)
        arch_head(b, "z", x, out, gaps[1], m["brick"], m["trim"], t=tt, wide=0.22)
        arch_head(b, "z", x, out, (11.0, 2.6, 13.6, 16.2), m["brick"], m["trim"], t=tt, wide=0.3)
    wall(b, "x", 8.0 + tt / 2, TX0, TX1, 16.6, m["brick"], bell, bottom=EAVE, t=tt)
    arch_head(b, "x", 8.0 + tt / 2, -1, bell[0], m["brick"], m["trim"], t=tt, wide=0.3)
    b.box((tm, 13.35, 11.0), (5.4, 0.2, 5.4), m["wood"], solid=True)
    for y, g in ((4.35, 0.12), (8.7, 0.12), (12.9, 0.16), (16.6, 0.3)):
        for x, z, sx, s in ((tm, TZ1, 6.0, 0.12), (TX0, 11.0 if y > 9 else 11.5, 0.12, 6.0 if y > 9 else 5.0), (TX1, 11.0 if y > 9 else 11.5, 0.12, 6.0 if y > 9 else 5.0)) + (((tm, 8.0, 6.0, 0.12),) if y > 9 else ()):
            b.box((x, y, z), (sx + 2 * g, 0.28, s + 2 * g), m["trim"])
    for z, s in ((TZ1 + 0.02, 1), (8.0 - 0.02, -1)):                          # the clock, front and back only
        b.seen.disc(bl((tm - (0.9 if s > 0 else 0.0), 10.7, z)), 0.95, 0.12, m["trim"], axis="y", sides=14)
        b.seen.disc(bl((tm - (0.9 if s > 0 else 0.0), 10.7, z + s * 0.05)), 0.8, 0.1, m["clock"], axis="y", sides=14)
        cx = tm - (0.9 if s > 0 else 0.0)
        b.beam((cx, 10.7, z + s * 0.12), (cx + 0.05 * s, 11.35, z + s * 0.12), 0.03, 0.08, m["iron"])
        b.beam((cx, 10.7, z + s * 0.12), (cx - 0.4 * s, 10.5, z + s * 0.12), 0.03, 0.1, m["iron"])
    b.seen.lathe(bl((tm, 0, 11.0))[:2], [(14.2, 0.75), (14.5, 0.55), (15.1, 0.42), (15.4, 0.15)], 10, m["gilt"])
    b.box((tm, 15.5, 11.0), (5.2, 0.2, 0.2), m["wood"])
    b.seen.prism(bl((tm, 16.75, 11.0)) + (7.3, 7.3), bl((tm, 17.7, 11.0)) + (5.7, 5.7), m["slate"])
    b.seen.prism(bl((tm, 17.7, 11.0)) + (5.7, 5.7), bl((tm, 24.4, 11.0)) + (0.12, 0.12), m["slate"])
    b.solid.prism(bl((tm, 16.75, 11.0)) + (7.3, 7.3), bl((tm, 24.4, 11.0)) + (0.12, 0.12), m["brick"])
    b.box((tm, 25.0, 11.0), (0.1, 1.5, 0.1), m["copper"])
    b.beam((tm - 0.7, 25.2, 11.0), (tm + 0.6, 25.2, 11.0), 0.05, 0.05, m["copper"])
    b.box((tm + 0.5, 25.3, 11.0), (0.5, 0.3, 0.04), m["copper"])               # a weathervane
    b.box((tm, 4.85, TZ1 + 0.08), (3.6, 0.6, 0.08), m["sign_panel"])          # the school's name
    # the doors behind the arch stand open into the hall
    door(b, "x", S - T / 2, 1, (tm, 2.4, 0.0, 3.0), m, leaves=2)
    b.box((tm + 1.95, 1.7, 12.0 - 2.0), (0.8, 1.0, 0.06), m["wood"])
    b.box((TX0 + 0.75, 0.4, 11.0), (0.5, 0.1, 2.6), m["wood"])
    b.hit((TX0 + 0.75, 0.22, 11.0), (0.5, 0.44, 2.6))
    b.box((tm, 4.0, 11.5), (0.5, 0.3, 0.5), m["lamp"])

    # --- inside, the ground floor ---
    c0 = F1 - 0.25
    partition(b, "x", 1.5, W + T, TX0 + 0.1, 0.04, c0, m, [(-15.3, 1.1), (-11.0, 1.0)])
    partition(b, "x", 1.5, TX1 - 0.1, E - T, 0.04, c0, m, [(2.4, 1.1), (4.8, 1.1)])
    partition(b, "x", -1.5, W + T, -9.0, 0.04, c0, m, [(-16.0, 1.1), (-14.0, 1.0), (-10.2, 1.0)])
    partition(b, "x", -1.5, -5.0, E - T, 0.04, c0, m, [(-3.9, 1.1), (4.2, 1.5), (6.2, 1.1)])
    for x, z0, z1 in ((-14.1, 1.5, S - T), (TX0, 1.5, S - T), (TX1, 1.5, S - T), (3.6, 1.5, S - T),
                      (-14.9, N + T, -1.5), (-12.0, N + T, -1.5), (-9.0, N + T, -1.5), (-5.0, N + T, -1.5), (3.1, N + T, -1.5), (5.3, N + T, -1.5)):
        partition(b, "z", x, z0, z1, 0.04, c0, m, dado=x in (TX0, TX1, 3.1, 5.3, -9.0, -5.0))
    classroom(b, (W + T, -14.2, 1.6, S - T), 0.04, "e", m, 3, 4, first=2.7, skip=((2, 3), (1, 3)))
    classroom(b, (TX1 + 0.1, 3.5, 1.6, S - T), 0.04, "w", m, 3, 3, first=2.6)
    classroom(b, (3.7, E - T, 1.6, S - T), 0.04, "e", m, 3, 3, first=2.6, skip=((0, 2),))
    classroom(b, (W + T, -15.0, N + T, -1.6), 0.04, "w", m, 3, 4, first=2.5, skip=((0, 3), (2, 3)))
    classroom(b, (-4.9, 3.0, N + T, -1.6), 0.04, "e", m, 3, 3, first=2.6, skip=((2, 2),))
    # the office: a counter, a desk, the clock everything is late by
    b.box((-12.1, 0.52, 3.9), (2.6, 1.04, 0.5), m["wood"], solid=True)
    b.box((-12.6, 0.38, 7.2), (1.5, 0.76, 0.8), m["wood"], solid=True)
    seat_at(b, -12.6, 0.04, 6.4, "s", m)
    b.box((-10.3, 0.7, 7.6), (0.5, 1.4, 1.6), m["steel"], solid=True)
    # the library, in what was the nurse's room
    for z in (-7.6, -5.9, -4.2):
        b.box((9.4, 0.8, z), (3.6, 1.6, 0.4), m["wood"], solid=True)
        for i, r in enumerate(("cereal_b", "dado", "cereal", "slate")):
            for y in (0.35, 0.85, 1.32):
                b.box((8.1 + i * 0.87, y, z), (0.8, 0.28, 0.46), m[r])
    table(b, 6.7, -6.6, 1.0, 1.8, m)
    # washrooms
    washroom(b, -14.7, -12.3, N + T, 0.04, 2, m)
    washroom(b, -11.8, -9.3, N + T, 0.04, 2, m)
    for x in (-12.35, -9.4):
        b.box((x, 0.8, -4.4), (0.4, 0.2, 1.6), m["tile"], solid=True)
    # the hall: coat pegs, a trophy case, globes
    for x0, x1, z in ((-23.2, -16.2, 1.36), (-23.0, -17.0, -1.36), (-3.0, 1.4, 1.36), (6.9, 11.0, -1.36)):
        b.box(((x0 + x1) / 2, 1.62, z), (x1 - x0, 0.1, 0.06), m["wood"])
        n = int((x1 - x0) / 0.75)
        for i in range(n):
            if (i * 7 + int(x0)) % 5 not in (0, 3):
                b.box((x0 + 0.4 + i * 0.75, 1.28, z), (0.3, 0.6, 0.14), m[("cereal_b", "slate", "cereal", "dado", "door")[(i * 3) % 5]])
    b.box((TX0 + 0.35, 1.0, 5.0), (0.45, 2.0, 2.4), m["wood"], solid=True)
    b.box((TX0 + 0.6, 1.3, 5.0), (0.04, 1.1, 2.1), m["glass"])
    for i, z in enumerate((4.3, 4.9, 5.6)):
        b.box((TX0 + 0.66, 1.0 + 0.06 * i, z), (0.12, 0.3 + 0.12 * i, 0.12), m["gilt"])
    for y in (c0, EAVE - 0.2):
        for x in (-20.0, -14.6, -7.2, -0.6, 5.0, 9.6):
            b.box((x, y - 0.3, 0.0), (0.03, 0.6, 0.03), m["iron"])
            b.seen.lathe(bl((x, 0, 0.0))[:2], [(y - 0.85, 0.12), (y - 0.72, 0.2), (y - 0.55, 0.1)], 6, m["lamp"])

    # --- the stair: up to the tall window and back ---
    z_top, z_land = -2.7, -6.1
    stair(b, "z", z_top, z_land, -8.9, -7.1, 0.04, 2.2, m["wood"])
    b.box((-7.0, 2.08, (N + T + z_land) / 2), (3.8, 0.24, z_land - N - T), m["wood"], solid=True)
    stair(b, "z", z_land, z_top, -6.9, -5.1, 2.2, F1, m["wood"])
    rail(b, (-7.0, 0.04, z_top), (-7.0, 2.2, z_land), m["iron"])
    rail(b, (-7.0, 2.2, z_land), (-7.0, F1, z_top), m["iron"])
    rail(b, (-8.9, F1, z_top), (-7.0, F1, z_top), m["iron"])
    rail(b, (-8.8, 2.2, N + T + 0.12), (-5.2, 2.2, N + T + 0.12), m["wood"])

    # --- inside, the upper floor: the art room takes the whole front west of the tower ---
    c1 = EAVE - 0.2
    partition(b, "x", 1.5, W + T, TX0 + 0.1, F1, c1, m, [(-12.0, 1.1), (-21.6, 1.1)])
    partition(b, "x", 1.5, TX1 - 0.1, E - T, F1, c1, m, [(-2.9, 1.1), (10.6, 1.1)])
    partition(b, "x", -1.5, W + T, -9.0, F1, c1, m, [(-17.5, 1.1), (-10.0, 1.1)])
    partition(b, "x", -1.5, -5.0, E - T, F1, c1, m, [(-3.9, 1.1), (3.4, 1.1)])
    for x, z0, z1 in ((TX0, 1.5, S - T), (TX1, 1.5, S - T), (3.9, 1.5, S - T), (-16.5, N + T, -1.5), (-9.0, N + T, -1.5), (-5.0, N + T, -1.5), (2.2, N + T, -1.5)):
        partition(b, "z", x, z0, z1, F1, c1, m, dado=x in (TX0, TX1))
    classroom(b, (TX1 + 0.1, 3.8, 1.6, S - T), F1, "e", m, 3, 3, first=2.7, skip=((1, 1),))
    classroom(b, (4.0, E - T, 1.6, S - T), F1, "w", m, 3, 3, first=2.6)
    classroom(b, (W + T, -16.6, N + T, -1.6), F1, "w", m, 3, 2, first=2.6)
    classroom(b, (-16.4, -9.1, N + T, -1.6), F1, "w", m, 3, 3, first=2.4, skip=((0, 2), (1, 2)))
    classroom(b, (-4.9, 2.1, N + T, -1.6), F1, "e", m, 3, 2, first=2.7)
    for x, z in ((-20.5, 5.0), (-16.8, 4.4), (-13.0, 6.0)):                     # the art room's tables
        b.box((x, F1 + 0.42, z), (2.4, 0.84, 1.2), m["desk"], solid=True)
        for s in (-1, 1):
            b.box((x - 0.5 * s, F1 + 0.24, z + s * 0.95), (0.36, 0.48, 0.36), m["wood"])
        b.box((x + 0.3, F1 + 0.87, z - 0.1), (0.7, 0.02, 0.5), m["sign_panel"])
        b.box((x - 0.6, F1 + 0.94, z + 0.2), (0.14, 0.2, 0.14), m[("cereal", "flag", "copper")[int(x) % 3]])
    for x, r in ((-22.6, "cereal"), (-19.2, "flag"), (-18.3, "copper"), (-15.0, "cereal_c"), (-14.2, "cereal_b")):
        b.box((x, F1 + 1.75, 1.64), (0.6, 0.45, 0.03), m[r])                   # what they painted
    b.box((8.6, F1 + 0.5, -7.4), (4.0, 1.0, 1.0), m["wood"], solid=True)       # the store room: a costume trunk, maps
    b.box((3.0, F1 + 0.9, -6.6), (0.6, 1.8, 2.4), m["wood"], solid=True)
    b.seen.lathe(bl((9.4, 0, -4.4))[:2], [(F1 + 0.6, 0.0), (F1 + 0.75, 0.24), (F1 + 0.95, 0.32), (F1 + 1.15, 0.24), (F1 + 1.3, 0.0)], 8, m["copper"])
    b.box((9.4, F1 + 0.3, -4.4), (0.3, 0.6, 0.3), m["wood"])
    # the tower room: the band's drum
    b.seen.lathe(bl((-8.6, 0, 12.2))[:2], [(F1, 0.5), (F1 + 0.8, 0.5)], 10, m["flag"])
    for i in range(3):
        b.box((-6.9 + i * 0.9, F1 + 0.24, 11.2 + 0.3 * (i % 2)), (0.4, 0.48, 0.4), m["chair"])

    # --- the 1924 hall ---
    hm = (E + HX1) / 2 + 0.6                                                     # its ridge, not quite central
    gable = [(E, HE), (hm, HR), (HX1, HE)]
    hf = [(17.4, 1.7, 1.6, 4.9), (20.9, 3.0, 1.6, 5.9), (24.4, 1.7, 1.6, 4.9), (28.2, 1.6, 0.0, 2.5)]
    wall(b, "x", HS - T / 2, E, HX1, gable, m["brick_b"], hf, line=m["plaster"], out=1, glazed=hf[:3])
    for g in hf[:3]:
        window(b, "x", HS - T / 2, 1, g, m, cols=3 if g[1] > 2 else 2, rows=4, sill="trim", head=None, solid=False)
        arch_head(b, "x", HS - T / 2, 1, g, m["brick_b"], m["trim"], wide=0.26)
    door(b, "x", HS - T / 2, 1, hf[3], m, leaves=2)
    b.box((28.2, 3.0, HS + 0.05), (2.2, 0.5, 0.08), m["sign_panel"])
    hb = [(15.4, 2.4, 0.0, 2.8), (21.8, 2.0, 3.2, 5.2), (26.6, 2.0, 3.2, 5.2)]
    wall(b, "x", HN + T / 2, E, HX1, gable, m["brick_b"], hb, line=m["plaster"], out=-1, glazed=hb[1:])
    door(b, "x", HN + T / 2, -1, hb[0], m, leaves=2)
    for g in hb[1:]:
        window(b, "x", HN + T / 2, -1, g, m, cols=3, rows=2, sill="trim", head="trim", solid=False)
    he = [(z, 1.9, 1.9, 4.5) for z in (-9.6, -6.6, -3.0, 0.2, 3.0)]
    wall(b, "z", HX1 - T / 2, HN, HS, HE, m["brick_b"], he, line=m["plaster"], out=1, glazed=he)
    for g in he:
        window(b, "z", HX1 - T / 2, 1, g, m, cols=2, rows=3, sill="trim", head="trim", solid=False)
    for z in (-11.6, -8.1, -4.8, -1.4, 1.6, 4.6):
        b.box((HX1 + 0.2, 2.2, z), (0.5, 4.4, 0.6), m["brick_b"], solid=True)
        b.box((HX1 + 0.2, 4.45, z), (0.6, 0.16, 0.7), m["trim"])
    wall(b, "z", E + T / 2, HN, N, HE, m["brick_b"], line=m["plaster"], out=-1)
    sheet(b, [(E - 0.4, HE - 0.1, HN - 0.4), (E - 0.4, HE - 0.1, HS + 0.4), (hm, HR + 0.15, HS + 0.4), (hm, HR + 0.15, HN - 0.4)][:4], 0.18, m["slate"], under=m["wood"])
    sheet(b, [(HX1 + 0.6, HE - 0.15, HS + 0.4), (HX1 + 0.6, HE - 0.15, HN - 0.4), (hm, HR + 0.15, HN - 0.4), (hm, HR + 0.15, HS + 0.4)], 0.18, m["slate"], under=m["wood"])
    b.beam((hm, HR + 0.18, HN - 0.4), (hm, HR + 0.18, HS + 0.4), 0.3, 0.16, m["copper"])
    for z in (-8.4, 0.9):
        b.box((hm, HR + 0.5, z), (1.0, 1.0, 1.0), m["copper"])
        b.gable((hm, HR + 1.0, z), (1.4, 1.4), 0.5, m["slate"], ridge="x", solid=False)
    for z in (-9.2, -5.6, -2.0, 1.6):                                           # iron trusses
        b.box(((E + HX1) / 2, HE - 0.1, z), (HX1 - E - 0.4, 0.14, 0.14), m["iron"])
        b.beam((E + 0.4, HE + 0.05, z), (hm, HR - 0.25, z), 0.14, 0.18, m["iron"])
        b.beam((HX1 - 0.3, HE + 0.05, z), (hm, HR - 0.25, z), 0.14, 0.18, m["iron"])
        for x in (17.0, hm, 26.0):
            b.beam((x, HE - 0.1, z), (x if x == hm else x + (0.9 if x < hm else -0.9), HR - 0.6 - 0.5 * abs(x - hm) * 0.75, z), 0.08, 0.08, m["iron"])
    for x, z in ((16.6, -3.8), (24.8, -3.8), (16.6, 2.9), (24.8, 2.9), (20.7, -7.4)):
        b.box((x, HE - 0.3, z), (1.2, 0.12, 0.4), m["lamp"])
    door(b, "z", E - T / 2, -1, (0.0, 1.8, 0.0, 2.6), m, leaves=2)
    # the court runs north and south; lunch is laid at the south end
    for x, z, sx, s in ((21.0, -11.2, 12.0, 0.07), (21.0, -1.0, 12.0, 0.07), (15.0, -6.1, 0.07, 10.2), (27.0, -6.1, 0.07, 10.2)):
        b.box((x, 0.045, z), (sx, 0.012, s), m["paint_line"])
    hoop(b, 21.0, HN + T + 0.75, "s", m)
    for z, x0 in ((0.6, 17.2), (2.6, 16.4)):
        for i in range(3):
            x = x0 + i * 3.1
            table(b, x, z, 2.6, 0.75, m, top="desk")
            for s in (-1, 1):
                b.box((x, 0.42, z + s * 0.62), (2.4, 0.05, 0.28), m["chair"])
    # the cereal works' gift: three hoppers on the wall, a bowl shelf, no charge
    for i, r in enumerate(("cereal", "cereal_b", "cereal_c")):
        x = E + 0.75
        zz = 1.9 + i * 0.95
        b.box((x, 2.05, zz), (0.7, 1.3, 0.8), m["glass"])
        b.box((x, 1.95, zz), (0.6, 1.0, 0.7), m[r])
        b.seen.prism(bl((x, 1.05, zz)) + (0.16, 0.16), bl((x, 1.4, zz)) + (0.7, 0.8), m["steel"])
        b.box((x, 2.74, zz), (0.78, 0.08, 0.86), m["steel"])
    b.box((E + 0.75, 0.42, 2.85), (0.8, 0.84, 2.9), m["steel"], solid=True)
    b.hit((E + 0.7, 1.8, 2.85), (0.8, 2.0, 2.9))
    b.box((E + 0.34, 3.3, 2.85), (0.06, 0.7, 2.8), m["sign_panel"])

    # --- the front: the bus canopy, the flag, the bicycle shed ---
    cx0, cx1, cz0, cz1 = -2.6, 13.2, 12.6, 15.8
    sheet(b, [(cx0, 3.3, cz0), (cx0, 2.95, cz1), (cx1, 2.95, cz1), (cx1, 3.3, cz0)], 0.1, m["copper"], under=m["wood"])
    for x in (-2.0, 1.8, 5.6, 9.2, 12.6):
        b.box((x, 1.5, 14.9), (0.12, 3.0, 0.12), m["iron"], solid=True)
        b.beam((x, 2.4, 14.9), (x, 3.05, 13.4), 0.07, 0.07, m["iron"])
    for x, w in ((3.7, 2.4), (10.9, 2.0)):
        b.box((x, 0.44, 13.3), (w, 0.07, 0.45), m["wood"])
        b.box((x, 0.21, 13.3), (w - 0.3, 0.42, 0.1), m["iron"])
        b.hit((x, 0.22, 13.3), (w, 0.45, 0.45))
    b.box((-0.1, 0.0, 16.9), (27.0, 0.24, 0.24), m["stone"])                    # the kerb
    flagpole(b, -13.2, 13.4, 9.5, m)
    sx0, sx1 = -30.4, -26.9
    sheet(b, [(sx0, 2.2, 8.6), (sx0, 2.2, 14.2), (sx1, 2.7, 14.2), (sx1, 2.7, 8.6)], 0.08, m["slate"])
    for x, z, h in ((sx0 + 0.1, 8.8, 2.1), (sx0 + 0.1, 14.0, 2.1), (sx1 - 0.1, 8.8, 2.6), (sx1 - 0.1, 14.0, 2.6)):
        b.box((x, h / 2, z), (0.1, h, 0.1), m["iron"], solid=True)
    pad(b, sx0, sx1, 8.6, 14.2, m["paving"])
    # they lean in a row along the shed
    for i, r in enumerate(("flag", "cereal", "copper", "flag")):
        bicycle(b, -30.0 + i * 0.75 + (0.35 if i > 1 else 0.0), 11.1 + 0.12 * (i % 3), m, r)

    # --- the yard behind: a hoop on a post, hopscotch, a climbing frame, the bins ---
    hoop(b, -11.6, -13.4, "e", m, wall_=False)
    for i, (x, z) in enumerate(((-4.0, -15.6), (-4.0, -14.9), (-4.35, -14.2), (-3.65, -14.2), (-4.0, -13.5), (-4.35, -12.8), (-3.65, -12.8), (-4.0, -12.1))):
        for s in (-1, 1):
            b.box((x + s * 0.32, 0.047, z), (0.06, 0.014, 0.7), m["paint_line"])
            b.box((x, 0.047, z + s * 0.32), (0.58, 0.014, 0.06), m["paint_line"])
    gx, gz = 8.6, -13.2
    for i in range(4):
        for j in range(3):
            b.box((gx + i * 0.9, 1.0 + 0.2 * (j == 1), gz - j * 0.9), (0.05, 2.0 + 0.4 * (j == 1), 0.05), m["flag"])
    for y in (0.7, 1.35, 2.0):
        for j in range(3):
            b.box((gx + 1.35, y, gz - j * 0.9), (2.7, 0.05, 0.05), m["flag"])
        for i in range(4):
            b.box((gx + i * 0.9, y, gz - 0.9), (0.05, 0.05, 1.8), m["flag"])
    b.hit((gx + 1.35, 1.0, gz - 0.9), (2.7, 2.0, 1.8))
    for x in (24.6, 25.9, 27.2):
        b.box((x, 0.6, HN - 0.9), (1.0, 1.2, 0.9), m["bin"], solid=True)
        b.box((x, 1.23, HN - 0.9), (1.06, 0.08, 0.96), m["iron"])

    notes = ("Oxgate north side: Mill School, 1894, on a lot of about 61 x 34 m. Two storeys of plum brick on a stone base "
             "under a steep slate roof (15.2 m), a bell tower left of the middle (24.4 m) with the step-free arched front "
             "door in its foot, a turret bay on the west, and the lighter-brick hall of 1924 on the east: gym and lunchroom, "
             "with three cereal hoppers the works fills. Both floors are walkable: a two-flight stair (35 degrees or less), "
             "classrooms, art room, office, library, washrooms, a passage to the yard. Bus canopy in front, bicycle shed, "
             "yard with a hoop and climbing frame behind. Blank sign boards (sign_panel).")
    finish(b, notes, (("front", 335, 14), ("back", 150, 18)), (0.0, 6.5, 0.0))


if __name__ == "__main__":
    build()
