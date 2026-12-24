"""Oxgate's row of five: five attached brick homes built together about 1905 for the works, and changed
one owner at a time ever since. Original design, nothing named or lettered.

Run with:  python3 art/build.py oxgate_row_five
Writes mods/base/models/oxgate_row_five.glb and its record to art/data/.

27.4 m long and 9.6 m deep, two storeys. The five homes are not one width (5.3, 5.7, 5.0, 5.5 and
5.9 m), their eaves are not one height, and brick fire walls stand up between their roofs where
they step. From the west: a plain one with a stoop and a hood and a chimney up its end wall; one
with a bay and a gable in its front wall; one painted cream that shares a porch with the second;
one with a glassed-in porch and a shed dormer; and one sided over in pale blue, with a porch that
wraps round the east end and is climbed from the side.

Walk-in: every home's ground floor, front door to back door: a front room, a doorway at least
1.1 m wide in the middle wall, a kitchen behind, and a back door to the yard. The stairs are shut
in behind a door and the upstairs is closed, as on the fourplex beside it. Floor top 0.45, up two
treads; every door 2.2 m high.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the fronts to +z. Zero on
the ground in the middle of the row.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, wall_pieces

COLOURS = {
    "brick": "#94503d", "brick_dark": "#6f3f33", "paint_cream": "#d9cfb2", "siding": "#9db4c4", "siding_line": "#86a0b2",
    "mortar": "#b3a796", "stone": "#bdb5a3", "trim": "#ece6d6", "trim_b": "#3d4a40", "roof": "#3f3b39", "roof_b": "#5a4a40",
    "glass": "#26323a", "sash": "#f0ede4", "plaster": "#e8e0cf", "plaster_b": "#dfe3d8", "plaster_c": "#efe1c8",
    "floor": "#8d6a45", "floor_b": "#a08560", "floor_c": "#7a5c3f", "lino": "#b8b39a", "deck": "#7d7568", "wood": "#6b4e35",
    "door_1": "#3e6048", "door_2": "#7c2f2a", "door_3": "#34557a", "door_4": "#c9a43c", "door_5": "#f1efe8",
    "door_in": "#d6cdb8", "dark": "#1c1d1e", "sofa_1": "#6f5843", "sofa_2": "#4c5d73", "sofa_3": "#7a6a4a",
    "sofa_4": "#5f3f3f", "sofa_5": "#888c84", "white": "#ecece6", "steel": "#9ca1a3", "cabinet": "#c9bfa6",
    "footing": "#76716a", "plant": "#4f6b45", "fence": "#8a7a62",
}

oc.reset()
m = {r: oc.mat(r, c, rough=0.35 if r in ("glass", "steel", "white") else 0.88) for r, c in COLOURS.items()}
b = Build("oxgate_row_five")
b.first = m["brick"]

WIDTHS = [5.3, 5.7, 5.0, 5.5, 5.9]
LEN = sum(WIDTHS)
BOUND = [-LEN / 2]
for w_ in WIDTHS:
    BOUND.append(BOUND[-1] + w_)
WZ = 9.6
N, S = -WZ / 2, WZ / 2
T, PT, IT = 0.25, 0.25, 0.12
FY = 0.45
CEIL = FY + 2.7
UP = CEIL + 0.25
EB = UP + 2.4
RISE = 2.2
OV = 0.3
GS, GH = FY + 0.85, FY + 2.25
US, UH = UP + 0.75, UP + 2.0
DH = FY + 2.2

# Each home: its stair's side ("l"/"r": the shut stair stands against that wall, in the back room), the
# middle wall's z, and in "a" (metres in from the stair side's inner face): the front door, the middle
# doorway, the back door; the front and back windows (a, width), upstairs too; eaves over the base; the
# outer wall's look; its door's colour; its floor; its walls inside.
HOMES = [
    dict(stair="l", zmid=0.6, door=4.075, mid=2.9, back=2.0, fw=[(1.9, 1.6)], bw=[(3.8, 1.2)], fu=[(1.4, 1.0), (3.6, 1.0)], bu=[(2.0, 1.0)],
         eave=0.0, wall="brick", door_c="door_1", floor="floor", inside="plaster"),
    dict(stair="l", zmid=0.2, door=4.65, mid=3.0, back=3.6, fw=[], bw=[(1.9, 1.4)], fu=[], bu=[(1.9, 1.1), (4.4, 0.7)],
         eave=0.35, wall="brick", door_c="door_2", floor="floor_c", inside="plaster_c"),
    dict(stair="r", zmid=0.9, door=3.95, mid=2.5, back=1.9, fw=[(1.9, 1.8)], bw=[(3.7, 1.0)], fu=[(2.3, 1.2), (0.75, 0.6)], bu=[(2.0, 1.0)],
         eave=0.1, wall="paint_cream", door_c="door_3", floor="floor_b", inside="plaster_b"),
    dict(stair="l", zmid=0.4, door=1.6, mid=3.4, back=4.2, fw=[(4.0, 1.3)], bw=[(1.9, 1.2)], fu=[(1.6, 0.9), (4.0, 1.2)], bu=[(1.5, 0.8), (3.8, 1.1)],
         eave=0.45, wall="brick_dark", door_c="door_4", floor="floor", inside="plaster"),
    dict(stair="r", zmid=0.0, door=1.0, mid=3.0, back=2.0, fw=[(3.6, 2.0)], bw=[(4.0, 1.6)], fu=[(1.0, 1.0), (3.6, 1.6)], bu=[(1.5, 1.0), (4.0, 1.0)],
         eave=0.2, wall="siding", door_c="door_5", floor="floor_b", inside="plaster_b"),
]
for i, h in enumerate(HOMES):
    x0, x1 = BOUND[i], BOUND[i + 1]
    h["x0"], h["x1"] = x0, x1
    h["in0"] = x0 + (T if i == 0 else PT / 2)
    h["in1"] = x1 - (T if i == 4 else PT / 2)
    h["Wi"] = h["in1"] - h["in0"]
    h["E"] = EB + h["eave"]


def X(h, a):
    """A distance in from the stair side's inner face, as x."""
    return h["in0"] + a if h["stair"] == "l" else h["in1"] - a


def span(h, a0, a1):
    xa, xb = X(h, a0), X(h, a1)
    return (min(xa, xb), max(xa, xb))


def put(along, u, y, d, su, sy, sd, mat, solid=False):
    if along == "x":
        b.box((u, y, d), (su, sy, sd), mat, solid=solid)
    else:
        b.box((d, y, u), (sd, sy, su), mat, solid=solid)


def window(along, at, out, mid, width, sill, head, hole=True, frame="stone", bars=1):
    yc, hh = (sill + head) / 2, head - sill
    face = at + out * (T / 2)
    g = at if hole else face + out * 0.01
    gs = 0.075 if hole else 0.03                     # the sash stands proud of the glass
    put(along, mid, yc, g, width, hh, 0.12 if hole else 0.04, m["glass"])           # thicker than its solid, so the picture shows glass
    if hole:
        if along == "x":
            b.hit((mid, yc, at), (width, hh, 0.10))
        else:
            b.hit((at, yc, mid), (0.10, hh, width))
    put(along, mid, sill - 0.05, face + out * 0.05, width + 0.2, 0.1, 0.12, m[frame])
    put(along, mid, head + 0.09, face + out * 0.02, width + 0.24, 0.18, 0.06, m[frame])
    put(along, mid, yc + hh * 0.05, g + out * gs, width, 0.06, 0.04, m["sash"])
    for s in (-1, 1):
        put(along, mid + s * (width / 2 - 0.03), yc, g + out * gs, 0.06, hh, 0.04, m["sash"])
    for k in range(1, bars + 1):
        put(along, mid - width / 2 + k * width / (bars + 1), yc + hh * 0.28, g + out * gs, 0.035, hh * 0.44, 0.035, m["sash"])


def door_frame(along, at, out, mid, width, bottom, head, mat):
    face = at + out * (T / 2 + 0.03)
    for s in (-1, 1):
        put(along, mid + s * (width / 2 + 0.06), (bottom + head) / 2, face, 0.12, head - bottom, 0.07, mat)
    put(along, mid, head + 0.08, face, width + 0.34, 0.16, 0.08, mat)


def steps(c, edge, direction, width, top, n, along="z", mat="stone", run=0.30):
    """n solid treads (n + 1 equal risers) falling from a deck at `top`, away from its edge."""
    for k in range(n):
        y = top * (n - k) / (n + 1)
        e = edge + direction * (run * k + run / 2)
        if along == "z":
            b.box((c, (y - 0.6) / 2, e), (width, y + 0.6, run), m[mat], solid=True)
        else:
            b.box((e, (y - 0.6) / 2, c), (run, y + 0.6, width), m[mat], solid=True)


def faced(along, at, a, b_, bottom, top, gaps, out_mat, in_mat, out, thick=T):
    for p0, p1, y0, y1 in wall_pieces(a, b_, bottom, top, gaps):
        mid, long = (p0 + p1) / 2, p1 - p0
        if along == "x":
            b.box((mid, (y0 + y1) / 2, at), (long, y1 - y0, thick), in_mat, solid=True, faces={"front" if out > 0 else "back": out_mat})
        else:
            b.box((at, (y0 + y1) / 2, mid), (thick, y1 - y0, long), in_mat, solid=True, faces={"left" if out > 0 else "right": out_mat})


def courses(along, at, out, a, b_, y0, y1, step, gaps, mat):
    """Thin lines on a wall's face (siding laps, a painted-over brick's coursing), broken at its openings."""
    y = y0
    while y < y1:
        for p0, p1, q0, q1 in wall_pieces(a, b_, y - 0.01, y + 0.01, gaps):
            put(along, (p0 + p1) / 2, y, at + out * (T / 2 + 0.006), p1 - p0, 0.022, 0.012, mat)
        y += step


def inner(along, at, a, b_, gaps, mat):
    for p0, p1, y0, y1 in wall_pieces(a, b_, FY, CEIL, gaps):
        put(along, (p0 + p1) / 2, (y0 + y1) / 2, at, p1 - p0, y1 - y0, IT, mat, solid=True)


def furn(h, a0, a1, z0, z1, y0, y1, mat, solid=True):
    xa, xb = span(h, a0, a1)
    b.box(((xa + xb) / 2, FY + (y0 + y1) / 2, (z0 + z1) / 2), (xb - xa, y1 - y0, z1 - z0), m[mat], solid=solid)


# ---- footing, floors, ceilings ----------------------------------------------------------------------
b.box((0, (FY - 1.2) / 2, 0), (LEN, FY + 1.2, WZ), m["footing"], solid=True)
b.box((0, FY - 0.08, 0), (LEN + 0.08, 0.1, WZ + 0.08), m["stone"])
for h in HOMES:
    cx, w = (h["in0"] + h["in1"]) / 2, h["Wi"]
    b.box((cx, FY + 0.01, (S - T + h["zmid"]) / 2), (w, 0.02, S - T - h["zmid"]), m[h["floor"]])
    b.box((cx, FY + 0.01, (N + T + h["zmid"]) / 2), (w, 0.02, h["zmid"] - N - T), m["lino"])
    b.box((cx, CEIL + 0.125, 0), (w, 0.25, WZ - 2 * T), m[h["inside"]], solid=True)

# ---- outer walls, each home's own --------------------------------------------------------------------
for i, h in enumerate(HOMES):
    out_mat = m[h["wall"]]
    frame = "trim" if h["wall"] == "siding" else "stone"
    fg = [(X(h, h["door"]), 1.1, FY, DH)] + [(X(h, a), w, GS, GH) for a, w in h["fw"]]
    if i == 1:
        fg.append((X(h, 2.0), 2.0, FY + 0.5, GH))                 # the bay
    bg = [(X(h, h["back"]), 1.0, FY, DH)] + [(X(h, a), w, GS, GH) for a, w in h["bw"]]
    faced("x", S - T / 2, h["x0"], h["x1"], FY, h["E"], fg, out_mat, m[h["inside"]], 1)
    faced("x", N + T / 2, h["x0"], h["x1"], FY, h["E"], bg, out_mat, m[h["inside"]], -1)
    for a, w in h["fw"]:
        window("x", S - T / 2, 1, X(h, a), w, GS, GH, frame=frame, bars=2 if w > 1.7 else 1)
    for a, w in h["bw"]:
        window("x", N + T / 2, -1, X(h, a), w, GS, GH, frame=frame, bars=1)
    for a, w in h["fu"]:
        window("x", S - T / 2, 1, X(h, a), w, US, UH, hole=False, frame=frame, bars=1 if w < 1.1 else 2)
    for a, w in h["bu"]:
        window("x", N + T / 2, -1, X(h, a), w, US, UH, hole=False, frame=frame)
    door_frame("x", S - T / 2, 1, X(h, h["door"]), 1.1, FY, DH, m["trim" if i != 3 else "trim_b"])
    door_frame("x", N + T / 2, -1, X(h, h["back"]), 1.0, FY, DH, m["trim"])
    # the front door stands open, swung in against the wall beside it; the back door too
    dx = X(h, h["door"])
    edge = h["in0"] if abs(dx - h["in0"]) < abs(dx - h["in1"]) else h["in1"]
    hx = dx - 0.55 if edge < dx else dx + 0.55
    b.box((hx + (0.03 if edge < dx else -0.03), FY + 1.1, S - T - 0.53), (0.05, 2.16, 1.04), m[h["door_c"]])
    b.box((hx + (0.06 if edge < dx else -0.06), FY + 1.55, S - T - 0.53), (0.02, 0.6, 0.5), m["glass"])
    bx_ = X(h, h["back"])
    b.box((bx_ + 0.5 + 0.03, FY + 1.1, N + T + 0.5), (0.05, 2.14, 0.98), m[h["door_c"]])
    # cornice under the eaves, each home its own
    b.box(((h["x0"] + h["x1"]) / 2, h["E"] - 0.14, S + 0.06), (h["x1"] - h["x0"], 0.26, 0.14), m["trim" if i in (2, 4) else "brick_dark" if i != 3 else "brick"])
    b.box(((h["x0"] + h["x1"]) / 2, h["E"] - 0.14, N - 0.06), (h["x1"] - h["x0"], 0.26, 0.14), m["trim" if i in (2, 4) else "brick_dark" if i != 3 else "brick"])
    if i == 0:
        for k in range(int((h["x1"] - h["x0"]) / 0.3)):
            b.box((h["x0"] + 0.15 + k * 0.3, h["E"] - 0.33, S + 0.05), (0.14, 0.1, 0.1), m["brick_dark"])
    if h["wall"] == "siding":
        courses("x", S - T / 2, 1, h["x0"], h["x1"], FY + 0.25, h["E"] - 0.3, 0.2, fg + [(X(h, a), w + 0.3, US - 0.1, UH + 0.2) for a, w in h["fu"]], m["siding_line"])
        courses("x", N + T / 2, -1, h["x0"], h["x1"], FY + 0.25, h["E"] - 0.3, 0.2, bg + [(X(h, a), w + 0.3, US - 0.1, UH + 0.2) for a, w in h["bu"]], m["siding_line"])

# end walls
H0, H4 = HOMES[0], HOMES[4]
wg = [(2.6, 1.1, GS, GH), (-3.3, 1.0, GS, GH)]
eg = [(2.0, 1.1, GS, GH), (-3.8, 0.9, GS + 0.4, GH)]
faced("z", BOUND[0] + T / 2, N + T, S - T, FY, H0["E"], wg, m["brick"], m[H0["inside"]], -1)
faced("z", BOUND[5] - T / 2, N + T, S - T, FY, H4["E"], eg, m["siding"], m[H4["inside"]], 1)
for z, w, s_, hd in wg:
    window("z", BOUND[0] + T / 2, -1, z, w, s_, hd)
for z, w, s_, hd in eg:
    window("z", BOUND[5] - T / 2, 1, z, w, s_, hd, frame="trim")
window("z", BOUND[0] + T / 2, -1, 0.9, 0.9, US, UH, hole=False)
window("z", BOUND[5] - T / 2, 1, 3.0, 1.0, US, UH, hole=False, frame="trim")
window("z", BOUND[5] - T / 2, 1, -2.0, 0.8, US, UH, hole=False, frame="trim")
courses("z", BOUND[5] - T / 2, 1, N, S, FY + 0.25, H4["E"] - 0.3, 0.2, eg + [(3.0, 1.3, US - 0.1, UH + 0.2), (-2.0, 1.1, US - 0.1, UH + 0.2)], m["siding_line"])
for sz in (N, S):                                                      # corner boards on the sided end
    b.box((BOUND[5] - 0.06, (FY + H4["E"]) / 2, sz + (0.015 if sz == S else -0.015)), (0.16, H4["E"] - FY, 0.04), m["trim"])
    b.box((BOUND[5] + 0.015, (FY + H4["E"]) / 2, sz + (-0.06 if sz == S else 0.06)), (0.04, H4["E"] - FY, 0.16), m["trim"])
# the painted-over brick still shows its courses faintly
c3 = HOMES[2]
courses("x", S - T / 2, 1, c3["x0"] + 0.02, c3["x1"] - 0.02, FY + 0.3, c3["E"] - 0.35, 0.45,
        [(X(c3, c3["door"]), 1.4, FY, DH + 0.2)] + [(X(c3, a), w + 0.3, GS - 0.1, GH + 0.2) for a, w in c3["fw"]] + [(X(c3, a), w + 0.3, US - 0.1, UH + 0.2) for a, w in c3["fu"]], m["stone"])

# party walls (solid, the full height of the higher neighbour), and fire walls over the roofs
for i in range(1, 5):
    x = BOUND[i]
    hi = max(HOMES[i - 1]["E"], HOMES[i]["E"])
    lo = min(HOMES[i - 1]["E"], HOMES[i]["E"])
    b.box((x, (FY + hi) / 2, 0), (PT, hi - FY, WZ - 2 * T), m["plaster"], solid=True)
    for z_far in (S + OV, N - OV):
        b.slab([(x - 0.16, z_far), (x + 0.16, z_far), (x + 0.16, 0.0), (x - 0.16, 0.0)], lo - 0.3, hi + RISE + 0.3, m["brick"],
               bottom_y=[lo - 0.3] * 4, top_y=[hi + 0.22, hi + 0.22, hi + RISE + 0.22, hi + RISE + 0.22])
        b.slab([(x - 0.2, z_far), (x + 0.2, z_far), (x + 0.2, 0.0), (x - 0.2, 0.0)], hi + 0.2, hi + RISE + 0.3, m["stone"],
               bottom_y=[hi + 0.2, hi + 0.2, hi + RISE + 0.2, hi + RISE + 0.2], top_y=[hi + 0.27, hi + 0.27, hi + RISE + 0.27, hi + RISE + 0.27])

# roofs, one per home
for i, h in enumerate(HOMES):
    w = h["x1"] - h["x0"] + (0.25 if i in (0, 4) else 0.0)
    cx = (h["x0"] + h["x1"]) / 2 + (-0.125 if i == 0 else 0.125 if i == 4 else 0.0)
    b.gable((cx, h["E"], 0), (w, WZ + 2 * OV), RISE, m["roof_b" if i == 3 else "roof"], ridge="x", ends=m["siding" if i == 4 else "brick"], solid=True)
    b.box((cx, h["E"] - 0.02, S + OV - 0.02), (w, 0.12, 0.05), m["trim"])
    b.box((cx, h["E"] - 0.02, N - OV + 0.02), (w, 0.12, 0.05), m["trim"])

# chimneys: up the west end wall; on the second's and fourth's ridges; none on the sided one
b.box((BOUND[0] - 0.3, (H0["E"] + RISE + 0.9 - 0.4) / 2, -1.0), (0.6, H0["E"] + RISE + 0.9 + 0.4, 1.0), m["brick"], solid=True)
b.box((BOUND[0] - 0.3, H0["E"] + RISE + 0.95, -1.0), (0.7, 0.1, 1.1), m["stone"])
for x, z, hgt in ((HOMES[1]["x1"] - 0.55, -0.4, 1.1), (HOMES[3]["x0"] + 0.7, 0.3, 0.8)):
    hh = HOMES[1]["E"] if x < 0 else HOMES[3]["E"]
    b.box((x, hh + RISE + hgt / 2 - 0.4, z), (0.55, hgt + 0.8, 0.75), m["brick"], solid=True)
    b.box((x, hh + RISE + hgt, z), (0.65, 0.08, 0.85), m["stone"])
    b.seen.lathe((x + 0.1, -z), [(hh + RISE + hgt, 0.08), (hh + RISE + hgt + 0.3, 0.07)], 6, m["roof_b"])

# ---- the second: a front bay and a gable in its front wall ---------------------------------------
h2 = HOMES[1]
bxc = X(h2, 2.0)
BD = 0.6
b.box((bxc, (FY + 0.5 - 0.6) / 2, S + BD / 2), (2.1, FY + 0.5 + 0.6, BD), m["brick"], solid=True)
b.box((bxc, FY + 0.52, S + BD / 2 + 0.02), (2.2, 0.06, BD + 0.08), m["stone"])
b.box((bxc, (FY + 0.55 + GH) / 2, S + BD - 0.07), (1.9, GH - FY - 0.55, 0.12), m["glass"])
for dx in (-0.98, -0.32, 0.32, 0.98):
    b.box((bxc + dx, (FY + 0.55 + GH) / 2, S + BD - 0.02), (0.08, GH - FY - 0.55, 0.06), m["sash"])
for dx in (-1.02, 1.02):
    b.box((bxc + dx, (FY + 0.55 + GH) / 2, S + BD / 2), (0.08, GH - FY - 0.55, BD), m["sash"])
b.hit((bxc, (FY + 0.55 + GH) / 2, S + BD - 0.07), (1.9, GH - FY - 0.55, 0.10))
b.slab([(bxc - 1.2, S + BD + 0.15), (bxc + 1.2, S + BD + 0.15), (bxc + 1.2, S), (bxc - 1.2, S)], GH + 0.05, GH + 0.7, m["roof"],
       bottom_y=[GH + 0.05, GH + 0.05, GH + 0.45, GH + 0.45], top_y=[GH + 0.13, GH + 0.13, GH + 0.53, GH + 0.53])
E2 = h2["E"]
GW = 2.6
b.box((bxc, (E2 - 0.3 + E2 + 1.25) / 2, (S - T + 0.0) / 2), (GW, 1.55, S - T), m["brick"])
b.box((bxc, (E2 - 0.3 + E2 + 1.25) / 2, S - T / 2), (GW, 1.55, T), m["brick"], solid=True)
b.gable((bxc, E2 + 1.25, (S + OV) / 2), (GW + 0.4, S + OV), 0.85, m["roof"], ridge="z", ends=m["brick"], solid=False)
window("x", S - T / 2, 1, bxc, 1.4, US, UH, hole=False, bars=2)
window("x", S - T / 2, 1, bxc, 0.5, E2 + 0.9, E2 + 1.55, hole=False, bars=0)
b.box((bxc, E2 + 1.18, S + 0.03), (GW + 0.06, 0.12, 0.08), m["trim"])

# ---- the fourth: a shed dormer -----------------------------------------------------------------
h4 = HOMES[3]
dxc = (h4["x0"] + h4["x1"]) / 2 + 0.2
E4 = h4["E"]
DZ = 2.6
b.box((dxc, E4 + 0.85, DZ / 2), (3.0, 1.3, DZ), m["roof_b"])
b.box((dxc, E4 + 0.95, DZ + 0.01), (3.0, 1.1, 0.04), m["brick_dark"])
b.slab([(dxc - 1.65, DZ + 0.2), (dxc + 1.65, DZ + 0.2), (dxc + 1.65, 0.0), (dxc - 1.65, 0.0)], E4 + 1.5, E4 + 2.2, m["roof_b"],
       bottom_y=[E4 + 1.5, E4 + 1.5, E4 + 2.1, E4 + 2.1], top_y=[E4 + 1.58, E4 + 1.58, E4 + 2.18, E4 + 2.18])
for dx in (-0.75, 0.75):
    b.box((dxc + dx, E4 + 1.0, DZ + 0.035), (0.95, 0.6, 0.03), m["glass"])
    b.box((dxc + dx, E4 + 0.67, DZ + 0.06), (1.05, 0.06, 0.06), m["trim"])
    b.box((dxc + dx, E4 + 1.0, DZ + 0.05), (0.04, 0.6, 0.03), m["sash"])

# ---- porches --------------------------------------------------------------------------------------
# the first: a stoop and a bracketed hood
d1 = X(HOMES[0], HOMES[0]["door"])
b.box((d1, (FY - 0.6) / 2, S + 0.55), (1.7, FY + 0.6, 1.1), m["stone"], solid=True)
steps(d1, S + 1.1, 1, 1.5, FY, 2)
b.slab([(d1 - 0.9, S + 1.0), (d1 + 0.9, S + 1.0), (d1 + 0.9, S), (d1 - 0.9, S)], DH + 0.25, DH + 0.7, m["roof"], solid=True,
       bottom_y=[DH + 0.25, DH + 0.25, DH + 0.55, DH + 0.55], top_y=[DH + 0.33, DH + 0.33, DH + 0.63, DH + 0.63])
for s in (-1, 1):
    b.beam((d1 + s * 0.8, DH - 0.25, S + 0.02), (d1 + s * 0.8, DH + 0.3, S + 0.85), 0.08, 0.08, m["trim_b"])
b.box((d1 + 0.95, FY + 0.55, S + 0.45), (0.45, 0.6, 0.45), m["steel"], solid=True)      # a bin by the step

# the second and third share one porch: two flights, a rail between them on the party line
d2, d3 = X(HOMES[1], HOMES[1]["door"]), X(HOMES[2], HOMES[2]["door"])
PA, PB, PD = d2 - 1.05, d3 + 1.05, 1.8
b.box(((PA + PB) / 2, (FY - 0.6) / 2, S + PD / 2), (PB - PA, FY + 0.6, PD), m["brick"], solid=True)
b.box(((PA + PB) / 2, FY - 0.03, S + PD / 2 + 0.02), (PB - PA + 0.06, 0.06, PD + 0.04), m["deck"])          # its solid is the brick under it: the painted porch draws no lip
steps(d2, S + PD, 1, 1.3, FY, 2, mat="deck")
steps(d3, S + PD, 1, 1.3, FY, 2, mat="deck")
for px in (PA + 0.1, BOUND[2], PB - 0.1):
    b.box((px, FY + 1.3, S + PD - 0.12), (0.16, 2.6, 0.16), m["trim"], solid=True)
b.box((BOUND[2], FY + 0.85, S + PD / 2 - 0.05), (0.06, 0.06, PD - 0.3), m["trim"], solid=True)
for k in range(1, 6):
    b.box((BOUND[2], FY + 0.45, S + k * (PD - 0.2) / 6), (0.04, 0.8, 0.04), m["trim"])
b.box(((PA + PB) / 2, FY + 2.66, S + PD - 0.12), (PB - PA + 0.1, 0.16, 0.14), m["trim"])
b.slab([(PA - 0.15, S + PD + 0.15), (PB + 0.15, S + PD + 0.15), (PB + 0.15, S), (PA - 0.15, S)], FY + 2.72, FY + 3.3, m["roof"], solid=True,
       bottom_y=[FY + 2.72, FY + 2.72, FY + 3.15, FY + 3.15], top_y=[FY + 2.8, FY + 2.8, FY + 3.23, FY + 3.23])
b.box((d2 - 0.85, FY + 0.3, S + 1.2), (0.5, 0.6, 0.5), m["plant"])                          # a planter on the second's half
b.box((d3 + 0.7, FY + 0.45, S + 1.25), (0.55, 0.9, 0.55), m["wood"], solid=True)            # a chair on the third's

# the fourth: a glassed-in porch over its door
d4 = X(HOMES[3], HOMES[3]["door"])
QA, QB, QD = d4 - 1.2, d4 + 1.2, 1.9
QZ = S + QD
b.box((d4, (FY - 0.6) / 2, S + QD / 2), (QB - QA, FY + 0.6, QD), m["brick_dark"], solid=True)
b.box((d4, FY + 0.01, S + QD / 2), (QB - QA - 0.2, 0.02, QD - 0.1), m["floor"])
qdoor = d4 + 0.25
for along, at, a0, a1, gaps_ in (("x", QZ - 0.06, QA, QB, [(qdoor, 1.05, FY, DH)]), ("z", QA + 0.06, S, QZ - 0.12, []), ("z", QB - 0.06, S, QZ - 0.12, [])):
    low = [(p0, p1) for p0, p1, y0, y1 in wall_pieces(a0, a1, FY, FY + 0.9, gaps_) if y1 > y0]
    for p0, p1 in low:
        put(along, (p0 + p1) / 2, FY + 0.45, at, p1 - p0, 0.9, 0.12, m["brick_dark"], solid=True)
    for p0, p1, y0, y1 in wall_pieces(a0, a1, FY + 0.9, FY + 2.3, gaps_):
        if y1 - y0 > 0.5:
            put(along, (p0 + p1) / 2, (y0 + y1) / 2, at, p1 - p0, y1 - y0, 0.12, m["glass"])
            if along == "x":
                b.hit(((p0 + p1) / 2, (y0 + y1) / 2, at), (p1 - p0, y1 - y0, 0.1))
            else:
                b.hit((at, (y0 + y1) / 2, (p0 + p1) / 2), (0.1, y1 - y0, p1 - p0))
            n = max(1, int((p1 - p0) / 0.55))
            for k in range(n + 1):
                put(along, p0 + k * (p1 - p0) / n, (y0 + y1) / 2, at, 0.06, y1 - y0, 0.07, m["trim_b"])
    put(along, (a0 + a1) / 2, FY + 2.36, at, a1 - a0, 0.12, 0.14, m["trim_b"], solid=True)
    put(along, (a0 + a1) / 2, FY + 0.93, at, a1 - a0, 0.06, 0.16, m["trim_b"])
door_frame("x", QZ - 0.06 - T / 2 + 0.06, 1, qdoor, 1.05, FY, DH, m["trim_b"])
steps(qdoor, QZ, 1, 1.3, FY, 2, mat="stone")
b.slab([(QA - 0.15, QZ + 0.15), (QB + 0.15, QZ + 0.15), (QB + 0.15, S), (QA - 0.15, S)], FY + 2.42, FY + 3.1, m["roof_b"], solid=True,
       bottom_y=[FY + 2.42, FY + 2.42, FY + 2.9, FY + 2.9], top_y=[FY + 2.5, FY + 2.5, FY + 2.98, FY + 2.98])

# the fifth: an open porch along its front and round the east end, its steps at the side
d5 = X(HOMES[4], HOMES[4]["door"])
RA, RE, RD, RZ0 = HOMES[4]["x0"] + 0.9, BOUND[5] + 1.3, 1.9, 1.4
RZ = S + RD
b.box(((RA + RE) / 2, (FY - 0.6) / 2, S + RD / 2), (RE - RA, FY + 0.6, RD), m["footing"], solid=True)
b.box((BOUND[5] + 0.65, (FY - 0.6) / 2, (RZ0 + S) / 2), (1.3, FY + 0.6, S - RZ0), m["footing"], solid=True)
b.box(((RA + RE) / 2, FY - 0.03, S + RD / 2), (RE - RA, 0.06, RD), m["deck"], solid=True)
b.box((BOUND[5] + 0.65, FY - 0.03, (RZ0 + S) / 2), (1.3, 0.06, S - RZ0), m["deck"], solid=True)
b.box(((RA + RE) / 2, (FY - 0.05) / 2, RZ - 0.02), (RE - RA, FY - 0.05, 0.03), m["dark"])     # lattice
steps(2.35, RE, 1, 1.4, FY, 2, along="x", mat="deck")
posts = [(RA + 0.08, RZ - 0.08), (d5 - 1.6, RZ - 0.08), (RE - 0.08, RZ - 0.08), (RE - 0.08, 3.2), (RE - 0.08, RZ0 + 0.08)]
for px, pz in posts:
    b.seen.lathe((px, -pz), [(FY, 0.08), (FY + 2.5, 0.07), (FY + 2.6, 0.1)], 8, m["trim"])
    b.hit((px, FY + 1.3, pz), (0.16, 2.6, 0.16))
for (xa, za), (xb, zb) in (((RA + 0.08, S), (RA + 0.08, RZ - 0.08)), ((RA + 0.08, RZ - 0.08), (RE - 0.08, RZ - 0.08)),
                           ((RE - 0.08, RZ - 0.08), (RE - 0.08, 3.1)), ((RE - 0.08, 1.6), (RE - 0.08, RZ0 + 0.08))):
    b.beam((xa, FY + 0.9, za), (xb, FY + 0.9, zb), 0.07, 0.07, m["trim"])
    if abs(xb - xa) > 0.01:
        b.hit(((xa + xb) / 2, FY + 0.5, za), (abs(xb - xa), 1.0, 0.08))
    else:
        b.hit((xa, FY + 0.5, (za + zb) / 2), (0.08, 1.0, abs(zb - za)))
    n = int(max(abs(xb - xa), abs(zb - za)) / 0.14)
    for k in range(1, n):
        f = k / n
        b.box((xa + f * (xb - xa), FY + 0.48, za + f * (zb - za)), (0.035, 0.8, 0.035), m["trim"])
b.slab([(RA - 0.15, RZ + 0.15), (RE + 0.15, RZ + 0.15), (RE + 0.15, S), (RA - 0.15, S)], FY + 2.6, FY + 3.2, m["roof"], solid=True,
       bottom_y=[FY + 2.6, FY + 2.6, FY + 3.0, FY + 3.0], top_y=[FY + 2.68, FY + 2.68, FY + 3.08, FY + 3.08])
b.slab([(BOUND[5], RZ0 - 0.15), (RE + 0.15, RZ0 - 0.15), (RE + 0.15, S), (BOUND[5], S)], FY + 2.6, FY + 3.2, m["roof"], solid=True,
       bottom_y=[FY + 3.0, FY + 2.6, FY + 2.6, FY + 3.0], top_y=[FY + 3.08, FY + 2.68, FY + 2.68, FY + 3.08])
b.box((d5 + 1.15, FY + 0.25, S + 0.5), (0.9, 0.5, 0.45), m["wood"], solid=True)               # a bench, 0.83 m short of the rail: room to walk by

# ---- back: each home a stoop of its own, and what divides the yards -------------------------------
for i, h in enumerate(HOMES):
    bx_ = X(h, h["back"])
    b.box((bx_, (FY - 0.6) / 2, N - 0.5), (1.4, FY + 0.6, 1.0), m["stone" if i != 4 else "deck"], solid=True)
    steps(bx_, N - 1.0, -1, 1.2, FY, 2, mat="stone" if i != 4 else "deck")
    if i in (1, 4):
        b.slab([(bx_ - 0.75, N - 0.8), (bx_ + 0.75, N - 0.8), (bx_ + 0.75, N), (bx_ - 0.75, N)], DH + 0.2, DH + 0.6, m["roof"],
               bottom_y=[DH + 0.2, DH + 0.2, DH + 0.45, DH + 0.45], top_y=[DH + 0.27, DH + 0.27, DH + 0.52, DH + 0.52])
for x, kind in ((BOUND[1], "boards"), (BOUND[3], "boards"), (BOUND[4], "hedge")):
    if kind == "boards":
        b.box((x, 0.9, N - 1.6), (0.06, 1.8, 3.2), m["fence"], solid=True)
        for k in range(4):
            b.box((x, 0.75, N - 0.1 - k * 1.0), (0.1, 1.5, 0.1), m["wood"])
    else:
        b.seen.prism((x, -(N - 1.5), -0.1, 0.7, 3.0), (x, -(N - 1.5), 1.3, 0.5, 2.8), m["plant"])
        b.hit((x, 0.6, N - 1.5), (0.7, 1.4, 3.0))
b.box((HOMES[2]["x0"] + 0.9, 0.4, N - 2.0), (0.6, 0.8, 0.6), m["steel"], solid=True)          # a bin in the open yard
b.seen.lathe((HOMES[0]["x0"] + 1.2, -(N - 3.4)), [(-0.3, 0.05), (2.1, 0.05), (2.12, 0.0)], 6, m["steel"])  # a clothes post

# ---- inside: the middle walls, the shut stairs, and each home's own things ------------------------
for i, h in enumerate(HOMES):
    zm = h["zmid"]
    inner("x", zm, h["in0"], h["in1"], [(X(h, h["mid"]), 1.1, FY, DH)], m[h["inside"]])
    xa, xb = span(h, 0.0, 0.95)
    b.box(((xa + xb) / 2, (FY + CEIL) / 2, zm - 1.55), (xb - xa, CEIL - FY, 3.1), m[h["inside"]], solid=True)
    fx = X(h, 0.95) + (0.02 if h["stair"] == "l" else -0.02)
    b.box((fx, FY + 1.03, zm - 0.65), (0.04, 2.06, 0.82), m["door_in"])
    b.box((fx + (0.03 if h["stair"] == "l" else -0.03), FY + 1.0, zm - 0.95), (0.04, 0.05, 0.05), m["steel"])
    for lz in ((zm + S) / 2, (zm + N) / 2):
        b.box(((h["in0"] + h["in1"]) / 2, CEIL - 0.06, lz), (0.3, 0.12, 0.3), m["sash"])

H = HOMES
# the first: sofa along the stair-side wall, a television, an armchair; a counter and a small table
furn(H[0], 0.05, 0.9, 1.6, 3.6, 0, 0.44, "sofa_1"); furn(H[0], 0.05, 0.25, 1.6, 3.6, 0.44, 0.85, "sofa_1", False)
furn(H[0], 1.2, 1.7, 2.2, 3.0, 0, 0.42, "wood")
furn(H[0], 0.1, 1.1, 0.68, 1.02, 0, 0.55, "wood"); furn(H[0], 0.2, 1.0, 0.8, 0.85, 0.55, 1.1, "dark", False)
furn(H[0], 2.6, 3.4, 3.6, 4.4, 0, 0.8, "sofa_3")
furn(H[0], H[0]["Wi"] - 0.6, H[0]["Wi"], -4.0, -0.8, 0, 0.9, "cabinet"); furn(H[0], H[0]["Wi"] - 0.64, H[0]["Wi"], -4.0, -0.8, 0.9, 0.94, "wood", False)
furn(H[0], H[0]["Wi"] - 0.66, H[0]["Wi"], -0.7, -0.05, 0, 1.7, "white")
furn(H[0], 1.2, 2.0, -2.3, -1.3, 0, 0.76, "wood")
# the second: a piano against the middle wall, a sofa along the stair side, a counter under the back window
furn(H[1], 0.1, 1.6, H[1]["zmid"] + 0.07, H[1]["zmid"] + 0.65, 0, 1.3, "dark")
furn(H[1], 0.05, 0.9, 2.8, 4.5, 0, 0.44, "sofa_2"); furn(H[1], 0.05, 0.25, 2.8, 4.5, 0.44, 0.85, "sofa_2", False)
furn(H[1], 2.0, 2.8, 2.2, 3.0, 0, 0.8, "sofa_4")
furn(H[1], 1.0, 3.6, 1.4, 3.2, 0, 0.01, "sofa_4", False)
furn(H[1], 0.05, 2.9, -4.55, -3.95, 0, 0.9, "cabinet"); furn(H[1], 0.05, 2.9, -4.55, -3.91, 0.9, 0.94, "wood", False)
furn(H[1], H[1]["Wi"] - 0.65, H[1]["Wi"], -1.2, -0.5, 0, 1.75, "white")
furn(H[1], 4.3, 5.4, -3.8, -2.6, 0, 0.76, "wood")
# the third: a sofa along the stair side, shelves on the middle wall; a counter on the far wall, a round table
furn(H[2], 0.05, 0.9, 1.4, 3.4, 0, 0.44, "sofa_3"); furn(H[2], 0.05, 0.25, 1.4, 3.4, 0.44, 0.85, "sofa_3", False)
furn(H[2], 1.0, 1.9, H[2]["zmid"] + 0.07, H[2]["zmid"] + 0.4, 0, 1.8, "wood")
furn(H[2], 1.2, 1.7, 2.0, 2.8, 0, 0.42, "wood")
furn(H[2], H[2]["Wi"] - 0.6, H[2]["Wi"], -4.0, -1.0, 0, 0.9, "cabinet"); furn(H[2], H[2]["Wi"] - 0.64, H[2]["Wi"], -4.0, -1.0, 0.9, 0.94, "wood", False)
xa, xb = span(H[2], 0.2, 1.0)
b.seen.lathe(((xa + xb) / 2, 3.6), [(FY + 0.0, 0.25), (FY + 0.05, 0.06), (FY + 0.72, 0.06), (FY + 0.74, 0.42), (FY + 0.78, 0.42)], 8, m["wood"])
b.hit(((xa + xb) / 2, FY + 0.39, -3.6), (0.84, 0.78, 0.84))
# the fourth: a sofa on the far wall, a desk on the stair side; a counter on the far wall, a fridge behind the stair
furn(H[3], H[3]["Wi"] - 0.9, H[3]["Wi"] - 0.05, 1.4, 3.4, 0, 0.44, "sofa_4"); furn(H[3], H[3]["Wi"] - 0.25, H[3]["Wi"] - 0.05, 1.4, 3.4, 0.44, 0.85, "sofa_4", False)
furn(H[3], 0.1, 1.0, H[3]["zmid"] + 0.07, H[3]["zmid"] + 0.42, 0, 0.55, "wood")
furn(H[3], 0.05, 0.65, 2.5, 3.8, 0, 0.76, "wood")
furn(H[3], H[3]["Wi"] - 0.6, H[3]["Wi"], -3.0, -0.2, 0, 0.9, "cabinet"); furn(H[3], H[3]["Wi"] - 0.64, H[3]["Wi"], -3.0, -0.2, 0.9, 0.94, "wood", False)
furn(H[3], 0.05, 0.7, -4.5, -3.85, 0, 1.7, "white")
furn(H[3], 1.3, 2.5, -2.0, -1.2, 0, 0.76, "wood")
# the fifth: a corner sofa and a television, a bicycle by the door; an L of counters, a table
furn(H[4], 3.4, 5.45, 3.6, 4.45, 0, 0.44, "sofa_5"); furn(H[4], 4.6, 5.45, 2.0, 3.6, 0, 0.44, "sofa_5")
furn(H[4], 3.4, 5.45, 4.25, 4.45, 0.44, 0.8, "sofa_5", False)
furn(H[4], 3.5, 4.3, 2.4, 3.2, 0, 0.4, "wood")
furn(H[4], 3.6, 5.0, H[4]["zmid"] + 0.07, H[4]["zmid"] + 0.42, 0, 0.5, "dark")
furn(H[4], 0.05, 0.35, 2.0, 3.7, 0, 1.0, "steel")
furn(H[4], 2.8, 5.5, -4.55, -3.95, 0, 0.9, "cabinet"); furn(H[4], 4.9, 5.5, -3.95, -2.0, 0, 0.9, "cabinet")
furn(H[4], 3.8, 4.8, -1.8, -0.9, 0, 0.76, "wood")

b.done(
    "Oxgate row of five: 27.4 x 9.6 m, five attached two-storey homes of different widths (5.3, 5.7, 5.0, 5.5, 5.9 m), "
    "eaves stepping between brick fire walls; a stoop and hood, a front bay and wall gable, a painted front sharing "
    "a porch, a glassed-in porch and shed dormer, a sided end with a wrap porch climbed from the side. Each ground "
    "floor walkable front door to back door; stairs shut, upstairs closed. Floor top 0.45; zero mid-row on the "
    "ground, fronts to +z.",
    shots=(("front", 22, 12), ("back", 200, 12)),
)
