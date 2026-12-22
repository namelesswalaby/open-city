"""Oxgate's fourplex: four rented homes in one 1920s building on the streets south of Main, two
down and two up, with one shared front door. Original design, nothing named or lettered.

Run with:  python3 art/build.py oxgate_fourplex
Writes mods/base/models/oxgate_fourplex.glb and its record to art/data/.

14.0 m wide (the plan's width for a fourplex) and 11.0 m deep, two storeys: a red-brick ground
floor, shingled upstairs, a hipped roof with one gable dormer off to the east. Nothing about it
is mirrored: the shared entry porch stands west of the middle, the west home is a one-bedroom
3.7 m wide with a bay on its side wall, the east home has two bedrooms, its own back door and a
two-storey back porch; the chimney climbs the east wall.

Walk-in: up three steps to the porch, through the front door into the stair hall, and left or
right into either ground-floor home through its open door. Every room has an open doorway at
least 1.0 m wide and 2.1 m high; the hall runs on to the back door and the yard. The upstairs
homes are shut (their stair is behind a closed door), as on the duplex.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front to +z. Zero on
the ground in the middle of the walls. The ground floor's top is 0.50.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, wall_pieces

COLOURS = {
    "brick": "#8b4a3b", "mortar": "#a9998a", "shingle": "#5e6b58", "shingle_line": "#4e5a49",
    "trim": "#e6dcc3", "sash": "#f2efe6", "roof": "#4b413c", "glass": "#26323a", "concrete": "#aaa59a",
    "plaster": "#e9e1d0", "plaster_b": "#d9e0d6", "floor": "#8d6a45", "floor_b": "#9c8467", "tile": "#c9cdc8",
    "deck": "#7c7466", "wood": "#6d4f36", "door": "#3f5a47", "door_in": "#d8cfbb", "dark": "#1c1d1e",
    "sofa_a": "#7a5a3c", "sofa_b": "#4f6075", "bedding": "#c9b89a", "bedding_b": "#9fae9c", "white": "#eeeeea",
    "steel": "#9ca1a3", "cabinet": "#c8bfa8", "footing": "#77726a", "plant": "#4f6b45",
}

oc.reset()
m = {r: oc.mat(r, c, rough=0.35 if r in ("glass", "steel", "white") else 0.88) for r, c in COLOURS.items()}
b = Build("oxgate_fourplex")
b.first = m["brick"]

WX, WZ = 14.0, 11.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T, IT = 0.25, 0.12
FY = 0.50                      # ground floor top
CEIL = FY + 2.75               # ground floor ceiling
UP = CEIL + 0.25               # upper floor top (closed)
EAVES = UP + 2.55
GS, GH = FY + 0.85, FY + 2.25  # ground windows' sill and head
US, UH = UP + 0.80, UP + 2.15  # upper windows
DH = FY + 2.25                 # door head
HALL_W, HALL_E = -3.0, -0.4    # the stair hall between the two ground-floor homes
STAIR_X0, STAIR_Z1 = -1.55, -0.2


def faced_wall(along, at, a, b_, bottom, top, gaps, out_mat, in_mat, out_sign, thick=T):
    """A wall whose outer face (towards out_sign) is out_mat and the rest in_mat; solid."""
    for p0, p1, y0, y1 in wall_pieces(a, b_, bottom, top, gaps):
        mid, long = (p0 + p1) / 2, p1 - p0
        if along == "x":
            face = {"front" if out_sign > 0 else "back": out_mat}
            b.box((mid, (y0 + y1) / 2, at), (long, y1 - y0, thick), in_mat, solid=True, faces=face)
        else:
            face = {"left" if out_sign > 0 else "right": out_mat}
            b.box((at, (y0 + y1) / 2, mid), (thick, y1 - y0, long), in_mat, solid=True, faces=face)


def inner_wall(along, at, a, b_, gaps, mat):
    for p0, p1, y0, y1 in wall_pieces(a, b_, FY, CEIL, gaps):
        mid, long = (p0 + p1) / 2, p1 - p0
        if along == "x":
            b.box((mid, (y0 + y1) / 2, at), (long, y1 - y0, IT), mat, solid=True)
        else:
            b.box((at, (y0 + y1) / 2, mid), (IT, y1 - y0, long), mat, solid=True)


def window(along, at, out, mid, width, sill, head, hole=True, muntins=1, frame="trim"):
    """A double-hung window: glass in the hole (solid behind, as glass), a sill, head and sides."""
    yc, h = (sill + head) / 2, head - sill
    face = at + out * (T / 2)
    g = at if hole else face + out * 0.01
    gs = 0.075 if hole else 0.03                     # the sash stands proud of the glass

    def put(u, y, d, su, sy, sd, mat):
        if along == "x":
            b.box((u, y, d), (su, sy, sd), mat)
        else:
            b.box((d, y, u), (sd, sy, su), mat)

    put(mid, yc, g, width, h, 0.12 if hole else 0.04, m["glass"])                 # thicker than its solid, so the picture shows glass
    if hole:
        if along == "x":
            b.hit((mid, yc, at), (width, h, 0.10))
        else:
            b.hit((at, yc, mid), (0.10, h, width))
    put(mid, sill - 0.04, face + out * 0.05, width + 0.22, 0.08, 0.12, m[frame])
    put(mid, head + 0.07, face + out * 0.03, width + 0.26, 0.14, 0.07, m[frame])
    for s in (-1, 1):
        put(mid + s * (width / 2 + 0.05), yc, face + out * 0.025, 0.10, h, 0.05, m[frame])
    put(mid, yc + h * 0.06, g + out * gs, width, 0.06, 0.04, m["sash"])          # meeting rail
    for k in range(1, muntins + 1):                                               # upper sash bars
        put(mid - width / 2 + k * width / (muntins + 1), yc + h * 0.28, g + out * gs, 0.035, h * 0.44, 0.035, m["sash"])


def door_frame(along, at, out, mid, width, bottom, head, mat):
    face = at + out * (T / 2 + 0.03)
    for s in (-1, 1):
        if along == "x":
            b.box((mid + s * (width / 2 + 0.06), (bottom + head) / 2, face), (0.12, head - bottom, 0.07), mat)
        else:
            b.box((face, (bottom + head) / 2, mid + s * (width / 2 + 0.06)), (0.07, head - bottom, 0.12), mat)
    if along == "x":
        b.box((mid, head + 0.08, face), (width + 0.34, 0.16, 0.08), mat)
    else:
        b.box((face, head + 0.08, mid), (0.08, 0.16, width + 0.34), mat)


def steps(x, z_edge, direction, width, top, n, along="z", mat="concrete", run=0.30):
    """n solid treads (n + 1 equal risers) falling from a deck at `top`, away from its edge at
    z_edge (or an x edge, along="x") in `direction`."""
    for k in range(n):
        y = top * (n - k) / (n + 1)
        c = z_edge + direction * (run * k + run / 2)
        if along == "z":
            b.box((x, (y - 0.6) / 2, c), (width, y + 0.6, run), m[mat], solid=True)
        else:
            b.box((c, (y - 0.6) / 2, x), (run, y + 0.6, width), m[mat], solid=True)


def furn(c, s, mat, solid=True):
    b.box(c, s, m[mat], solid=solid)


# ---- footing and floors ------------------------------------------------------------------------
b.box((0, (FY - 1.2) / 2, 0), (WX, FY + 1.2, WZ), m["footing"], solid=True)
b.box((0, FY - 0.06, 0), (WX + 0.10, 0.10, WZ + 0.10), m["concrete"])                  # water table
b.box(((W + HALL_W) / 2, FY + 0.01, 0), (HALL_W - W - 2 * T, 0.02, WZ - 2 * T), m["floor"])
b.box(((HALL_W + HALL_E) / 2, FY + 0.01, 0), (HALL_E - HALL_W, 0.02, WZ - 2 * T), m["floor_b"])
b.box(((HALL_E + E) / 2, FY + 0.01, 0), (E - HALL_E - T, 0.02, WZ - 2 * T), m["floor"])
for z0, z1, x0, x1 in ((-5.25, -3.4, -4.4, -3.06), (-5.25, -2.2, 3.46, 6.75)):           # bathroom tile
    b.box(((x0 + x1) / 2, FY + 0.025, (z0 + z1) / 2), (x1 - x0, 0.01, z1 - z0), m["tile"])

# ---- outer walls: brick down, shingle up ------------------------------------------------------
BAY_Z = 3.2
front_g = [("win", -5.0, 1.5), ("door", -1.7, 1.25), ("win", 1.4, 2.1), ("win", 5.1, 1.15)]
front_u = [("win", -5.6, 1.0), ("win", -3.7, 1.0), ("win", -1.7, 0.7), ("win", 1.0, 1.15), ("win", 3.1, 1.15)]
back_g = [("win", -5.4, 1.1), ("door", -2.27, 1.1), ("door", 0.7, 1.1), ("win", 2.4, 1.2), ("high", 5.6, 0.7)]
back_u = [("win", -5.4, 1.1), ("win", -3.4, 0.7), ("door", 0.7, 1.0), ("win", 2.4, 1.2), ("win", 5.6, 0.9)]
west_g = [("bay", BAY_Z, 2.1), ("win", -0.6, 1.0), ("win", -3.9, 1.1)]
west_u = [("win", 3.6, 1.0), ("win", 1.6, 1.0), ("win", -2.6, 1.1)]
east_g = [("win", 3.4, 1.1), ("win", -0.8, 1.1), ("high", -3.7, 0.6)]
east_u = [("win", 3.4, 1.1), ("win", -1.2, 1.0), ("win", -3.9, 0.8)]


def gaps(spec, level):
    out = []
    for kind, mid, w in spec:
        if level == 0:
            if kind == "door":
                out.append((mid, w, FY, DH))
            elif kind == "high":
                out.append((mid, w, FY + 1.45, GH))
            elif kind == "bay":
                out.append((mid, w, FY + 0.55, GH))
            else:
                out.append((mid, w, GS, GH))
        elif kind == "win":
            out.append((mid, w, US, UH))
    return out


walls = [("x", S - T / 2, W, E, 1, front_g, front_u), ("x", N + T / 2, W, E, -1, back_g, back_u),
         ("z", W + T / 2, N + T, S - T, -1, west_g, west_u), ("z", E - T / 2, N + T, S - T, 1, east_g, east_u)]
for along, at, a, b_, out, g0, g1 in walls:
    faced_wall(along, at, a, b_, FY, UP, gaps(g0, 0), m["brick"], m["plaster"], out)
    faced_wall(along, at, a, b_, UP, EAVES, [], m["shingle"], m["shingle"], out)       # upstairs shut: its windows are on the face
    for kind, mid, w in g0:
        if kind in ("win", "high"):
            window(along, at, out, mid, w, FY + 1.45 if kind == "high" else GS, GH, muntins=0 if kind == "high" else (2 if w > 1.8 else 1))
    for kind, mid, w in g1:
        if kind == "win":
            window(along, at, out, mid, w, US, UH, hole=False, muntins=1 if w < 1.0 else 2)
        elif kind == "door":                                         # the shut upstairs back door
            face = at + out * (T / 2 + 0.01)
            b.box((mid, UP + 1.05, face), (w, 2.1, 0.04), m["door"])
            b.box((mid, UP + 1.55, face + out * 0.02), (w * 0.6, 0.6, 0.02), m["glass"])
            door_frame(along, at, out, mid, w, UP, UP + 2.1, m["trim"])

# belt course between brick and shingle, shingle courses, soldier course over the ground windows
b.box((0, UP - 0.02, 0), (WX + 0.10, 0.16, WZ + 0.10), m["trim"])
for k in range(1, 7):
    y = UP + 0.35 * k
    if y > EAVES - 0.2:
        break
    for along, at, a, b_, out, g0, g1 in walls:
        for p0, p1, y0, y1 in wall_pieces(a - T, b_ + T, y - 0.01, y + 0.01, gaps(g1, 1)):
            if along == "x":
                b.box(((p0 + p1) / 2, y, at + out * (T / 2 + 0.006)), (p1 - p0, 0.025, 0.012), m["shingle_line"])
            else:
                b.box((at + out * (T / 2 + 0.006), y, (p0 + p1) / 2), (0.012, 0.025, p1 - p0), m["shingle_line"])
for along, at, a, b_, out, g0, g1 in walls:                          # a darker mortar line at sill height
    for p0, p1, y0, y1 in wall_pieces(a - T, b_ + T, GS - 0.13, GS - 0.11, gaps(g0, 0)):
        if along == "x":
            b.box(((p0 + p1) / 2, GS - 0.12, at + out * (T / 2 + 0.006)), (p1 - p0, 0.03, 0.012), m["mortar"])
        else:
            b.box((at + out * (T / 2 + 0.006), GS - 0.12, (p0 + p1) / 2), (0.012, 0.03, p1 - p0), m["mortar"])
for sx in (W, E):                                                    # corner boards upstairs
    for sz in (N, S):
        b.box((sx + (0.07 if sx == W else -0.07), (UP + EAVES) / 2, sz + (0.015 if sz == S else -0.015)), (0.16, EAVES - UP, 0.04), m["trim"])
        b.box((sx + (0.015 if sx == E else -0.015), (UP + EAVES) / 2, sz + (-0.07 if sz == S else 0.07)), (0.04, EAVES - UP, 0.16), m["trim"])
b.box((0, EAVES - 0.12, 0), (WX + 0.06, 0.24, WZ + 0.06), m["trim"])  # frieze

# ceiling over the ground floor (upstairs shut)
b.box((0, CEIL + 0.125, 0), (WX - 2 * T, 0.25, WZ - 2 * T), m["plaster"], solid=True)

# ---- the west bay (the one-bedroom's living room) --------------------------------------------
BD, BW = 0.75, 2.1
bx = W - BD / 2
b.box((bx, (FY + 0.55) / 2 - 0.3, BAY_Z), (BD, FY + 0.55 + 0.6, BW + 0.3), m["brick"], solid=True)
b.box((bx - 0.02, FY + 0.58, BAY_Z), (BD + 0.08, 0.07, BW + 0.38), m["concrete"])
for zz in (BAY_Z - BW / 2 - 0.06, BAY_Z + BW / 2 + 0.06):
    b.box((bx, (FY + 0.62 + GH) / 2, zz), (BD, GH - FY - 0.62, 0.12), m["trim"])
b.box((W - BD + 0.07, (FY + 0.62 + GH) / 2, BAY_Z), (0.12, GH - FY - 0.62, BW), m["glass"])
for zz in (-0.55, 0.0, 0.55):
    b.box((W - BD + 0.02, (FY + 0.62 + GH) / 2, BAY_Z + zz), (0.06, GH - FY - 0.62, 0.07), m["sash"])
b.box((W - BD + 0.04, GH - 0.45, BAY_Z), (0.06, 0.05, BW), m["sash"])
b.hit((W - BD + 0.07, (FY + 0.62 + GH) / 2, BAY_Z), (0.10, GH - FY - 0.62, BW))
b.box((bx + 0.12, FY + 0.55, BAY_Z), (BD - 0.1, 0.06, BW), m["wood"])                   # window seat board
b.slab([(W - BD - 0.18, BAY_Z - BW / 2 - 0.25), (W, BAY_Z - BW / 2 - 0.25), (W, BAY_Z + BW / 2 + 0.25), (W - BD - 0.18, BAY_Z + BW / 2 + 0.25)],
       GH + 0.12, GH + 0.7, m["roof"], bottom_y=[GH + 0.12, GH + 0.55, GH + 0.55, GH + 0.12], top_y=[GH + 0.2, GH + 0.63, GH + 0.63, GH + 0.2])
b.box((bx - 0.05, GH + 0.08, BAY_Z), (BD + 0.12, 0.12, BW + 0.42), m["trim"])

# ---- chimney up the east wall, off-centre ----------------------------------------------------
CZ = 1.4
b.box((E + 0.30, (EAVES + 0.8 - 0.4) / 2, CZ), (0.60, EAVES + 0.8 + 0.4, 1.05), m["brick"], solid=True)
b.box((E + 0.22, EAVES + 2.2, CZ), (0.46, 2.8, 0.82), m["brick"], solid=True)
b.box((E + 0.22, EAVES + 3.62, CZ), (0.56, 0.1, 0.92), m["concrete"])
b.box((E + 0.22, EAVES + 3.75, CZ + 0.15), (0.2, 0.18, 0.2), m["dark"])
b.box((E + 0.30, EAVES + 0.85, CZ), (0.64, 0.08, 1.09), m["concrete"])

# ---- the hipped roof and the gable dormer -----------------------------------------------------
OV = 0.45
RW, RD, RISE = WX + 2 * OV, WZ + 2 * OV, 2.7
b.seen.prism((0, 0, EAVES, RW, RD), (0, 0, EAVES + RISE, RW - RD, 0.05), m["roof"])
b.solid.prism((0, 0, EAVES, RW, RD), (0, 0, EAVES + RISE, RW - RD, 0.05), b.first)
b.box((0, EAVES - 0.04, 0), (RW, 0.1, RD), m["trim"])                # soffit and fascia
DX, DZ0, DZ1, DWID = 3.1, 0.3, 4.6, 2.3
DY0 = EAVES + 0.35
DY1 = EAVES + 1.75
b.box((DX, (DY0 + DY1) / 2, (DZ0 + DZ1) / 2), (DWID, DY1 - DY0, DZ1 - DZ0), m["shingle"])
b.gable((DX, DY1, (DZ0 + DZ1) / 2 + 0.15), (DWID + 0.4, DZ1 - DZ0 + 0.3), 0.7, m["roof"], ridge="z", ends=m["shingle"], solid=False)
b.box((DX, DY0 + 0.75, DZ1 + 0.005), (1.15, 0.75, 0.03), m["glass"])
b.box((DX, DY0 + 0.75, DZ1 + 0.02), (0.05, 0.75, 0.03), m["sash"])
b.box((DX, DY0 + 0.33, DZ1 + 0.04), (1.35, 0.07, 0.08), m["trim"])
b.box((DX, DY0 + 1.18, DZ1 + 0.04), (1.35, 0.1, 0.06), m["trim"])

# ---- the front porch: west of the middle, three steps, one brick pier and one post -------------
PX0, PX1, PD = -3.55, 0.15, 2.05
PZ1 = S + PD
b.box(((PX0 + PX1) / 2, (FY - 0.6) / 2, (S + PZ1) / 2), (PX1 - PX0, FY + 0.6, PD), m["brick"], solid=True)
b.box(((PX0 + PX1) / 2, FY - 0.02, (S + PZ1) / 2 + 0.03), (PX1 - PX0 + 0.08, 0.06, PD + 0.06), m["concrete"], solid=True)
steps(-1.7, PZ1 + 0.03, 1, 1.9, FY, 2)
# a squat brick pier with a tapered post on the west corner; a plain turned post on the east
b.box((PX0 + 0.25, FY + 0.5, PZ1 - 0.25), (0.48, 1.0, 0.48), m["brick"], solid=True)
b.box((PX0 + 0.25, FY + 1.03, PZ1 - 0.25), (0.56, 0.07, 0.56), m["concrete"])
b.seen.prism((PX0 + 0.25, -(PZ1 - 0.25), FY + 1.06, 0.30, 0.30), (PX0 + 0.25, -(PZ1 - 0.25), FY + 2.55, 0.18, 0.18), m["trim"])
b.hit((PX0 + 0.25, FY + 1.8, PZ1 - 0.25), (0.3, 1.5, 0.3))
b.seen.lathe((PX1 - 0.2, -(PZ1 - 0.2)), [(FY, 0.11), (FY + 0.25, 0.11), (FY + 0.3, 0.08), (FY + 2.45, 0.07), (FY + 2.55, 0.11)], 8, m["trim"])
b.hit((PX1 - 0.2, FY + 1.3, PZ1 - 0.2), (0.2, 2.6, 0.2))
# a railing along the west side only, and a low wall stub east of the steps
b.box((PX0 + 0.06, FY + 0.88, (S + PZ1 - 0.5) / 2), (0.08, 0.07, PD - 0.5), m["trim"], solid=True)
b.box((PX0 + 0.06, FY + 0.12, (S + PZ1 - 0.5) / 2), (0.08, 0.05, PD - 0.5), m["trim"])
for k in range(1, 8):
    b.box((PX0 + 0.06, FY + 0.5, S + k * (PD - 0.5) / 8), (0.04, 0.72, 0.04), m["trim"])
b.box((-0.45, FY + 0.35, PZ1 - 0.2), (0.75, 0.7, 0.3), m["brick"], solid=True)
b.box((-0.45, FY + 0.72, PZ1 - 0.2), (0.82, 0.05, 0.36), m["concrete"])
b.box((-0.45, FY + 0.86, PZ1 - 0.2), (0.5, 0.22, 0.24), m["plant"])
# shed roof
b.box(((PX0 + PX1) / 2, FY + 2.62, PZ1 - 0.22), (PX1 - PX0 + 0.1, 0.18, 0.16), m["trim"], solid=True)
b.slab([(PX0 - 0.2, PZ1 + 0.25), (PX1 + 0.2, PZ1 + 0.25), (PX1 + 0.2, S), (PX0 - 0.2, S)], FY + 2.7, FY + 3.4, m["roof"], solid=True,
       bottom_y=[FY + 2.7, FY + 2.7, FY + 3.2, FY + 3.2], top_y=[FY + 2.8, FY + 2.8, FY + 3.3, FY + 3.3])
b.box(((PX0 + PX1) / 2, FY + 2.68, PZ1 + 0.24), (PX1 - PX0 + 0.42, 0.14, 0.04), m["trim"])
# the front door: frame, transom, the leaf swung in against the hall's west wall, four mailboxes
door_frame("x", S - T / 2, 1, -1.7, 1.25, FY, DH, m["trim"])
b.box((-1.7, DH + 0.25, S + 0.01), (1.25, 0.3, 0.03), m["glass"])
b.box((-1.7, DH + 0.42, S + 0.03), (1.6, 0.08, 0.08), m["trim"])
b.box((HALL_W + IT / 2 + 0.03, FY + 1.1, S - T - 0.62), (0.05, 2.18, 1.18), m["door"])
b.box((HALL_W + IT / 2 + 0.06, FY + 1.5, S - T - 0.62), (0.02, 0.7, 0.6), m["glass"])
for k in range(4):
    b.box((-0.72 + (k % 2) * 0.27, FY + 1.35 + (k // 2) * 0.3, S + 0.06), (0.24, 0.26, 0.1), m["steel"] if k != 2 else m["door"])
b.box((-2.75, DH + 0.05, S + 0.08), (0.14, 0.18, 0.12), m["sash"])                       # porch lamp

# ---- the hall: stair behind a shut door, back door to the yard --------------------------------
inner_wall("z", HALL_W, N + T, S - T, [(3.4, 1.1, FY, DH)], m["plaster_b"])
inner_wall("z", HALL_E, N + T, S - T, [(3.4, 1.1, FY, DH)], m["plaster_b"])
b.box(((STAIR_X0 + HALL_E) / 2, (FY + CEIL) / 2, (N + T + STAIR_Z1) / 2), (HALL_E - STAIR_X0, CEIL - FY, STAIR_Z1 - N - T), m["plaster_b"], solid=True)
b.box(((STAIR_X0 + HALL_E) / 2 - 0.02, FY + 1.05, STAIR_Z1 + 0.02), (0.86, 2.1, 0.04), m["door_in"])
b.box(((STAIR_X0 + HALL_E) / 2 + 0.3, FY + 1.0, STAIR_Z1 + 0.05), (0.05, 0.05, 0.05), m["steel"])
door_frame("x", N + T / 2, -1, -2.27, 1.1, FY, DH, m["trim"])
b.box((-2.86, FY + 1.1, N + T + 0.56), (0.05, 2.16, 1.06), m["door"])                    # back door, open against the hall's west wall
b.box((-2.25, FY + 0.012, 4.4), (1.2, 0.01, 0.8), m["sofa_b"])                           # hall runner rug
b.box((-2.25, FY + 0.012, 1.4), (1.0, 0.01, 2.6), m["sofa_a"])
b.box(((HALL_W + HALL_E) / 2, CEIL - 0.1, 2.4), (0.3, 0.12, 0.3), m["sash"])              # hall lamp

# ---- west home: a one-bedroom (living with the bay, kitchen, bedroom, bath) -------------------
AW = W + T
inner_wall("x", 1.2, AW, HALL_W, [(-5.0, 1.1, FY, DH)], m["plaster"])
inner_wall("x", -2.4, AW, HALL_W, [(-5.15, 1.0, FY, DH)], m["plaster"])
inner_wall("z", -4.6, N + T, -3.4, [], m["plaster"])
inner_wall("x", -3.4, -4.6, HALL_W, [(-3.8, 1.0, FY, DH)], m["plaster"])
b.box((HALL_W - IT / 2 - 0.03, FY + 1.08, 4.47), (0.05, 2.14, 1.04), m["door_in"])       # its front door, open against the hall wall
# living room
furn((-5.3, FY + 0.22, 4.55), (2.0, 0.44, 0.85), "sofa_a")
furn((-5.3, FY + 0.55, 4.92), (2.0, 0.5, 0.18), "sofa_a", solid=False)
furn((-5.3, FY + 0.2, 3.6), (0.9, 0.4, 0.5), "wood")
furn((-3.55, FY + 0.45, 2.1), (0.55, 0.9, 1.0), "wood")                                  # radio cabinet
furn((-6.35, FY + 0.012, 3.2), (0.5, 0.02, 0.5), "plant", solid=False)
# kitchen along the west wall
furn((AW + 0.31, FY + 0.45, -0.85), (0.62, 0.9, 2.2), "cabinet")
furn((AW + 0.31, FY + 0.92, -0.85), (0.66, 0.04, 2.24), "wood", solid=False)
furn((AW + 0.33, FY + 0.94, -0.3), (0.45, 0.02, 0.5), "steel", solid=False)
furn((AW + 0.33, FY + 0.45, 0.65), (0.66, 0.9, 0.7), "white")                             # stove
furn((-3.45, FY + 0.85, -1.95), (0.65, 1.7, 0.7), "white")                                # icebox
furn((-4.4, FY + 0.38, 0.2), (0.9, 0.76, 0.75), "wood")                                   # small table
for zz in (-0.35, 0.75):
    furn((-4.4, FY + 0.23, zz), (0.42, 0.46, 0.42), "wood", solid=False)
# bedroom
furn((-5.75, FY + 0.28, -4.5), (2.0, 0.56, 1.4), "bedding")                              # head to the west wall
furn((-6.71, FY + 0.6, -4.5), (0.08, 0.7, 1.45), "wood", solid=False)
furn((-6.4, FY + 0.95, -2.8), (0.6, 1.9, 0.55), "wood")                                   # wardrobe
# bath
furn((-3.83, FY + 0.3, -4.85), (1.4, 0.6, 0.72), "white")

# ---- east home: two bedrooms (living, front bedroom; kitchen, bedroom, bath behind) -----------
BE = E - T
inner_wall("z", 3.4, N + T, S - T, [(1.6, 1.05, FY, DH), (-0.8, 1.05, FY, DH), (-3.6, 1.0, FY, DH)], m["plaster_b"])
inner_wall("x", 0.6, HALL_E, 3.4, [(1.5, 1.8, FY, DH)], m["plaster_b"])
inner_wall("x", 0.6, 3.4, BE, [], m["plaster_b"])
inner_wall("x", -2.2, 3.4, BE, [], m["plaster_b"])
b.box((HALL_E + IT / 2 + 0.03, FY + 1.08, 2.3), (0.05, 2.14, 1.04), m["door_in"])
# living room
furn((1.6, FY + 0.22, 4.6), (2.2, 0.44, 0.85), "sofa_b")
furn((1.6, FY + 0.55, 4.97), (2.2, 0.5, 0.18), "sofa_b", solid=False)
furn((2.95, FY + 0.22, 3.2), (0.8, 0.44, 0.8), "sofa_a")
furn((0.05, FY + 0.95, 1.6), (0.35, 1.9, 1.0), "wood")                                    # bookcase
furn((1.5, FY + 0.012, 3.2), (2.0, 0.02, 1.4), "sofa_a", solid=False)                     # rug
# front bedroom
furn((5.4, FY + 0.28, 3.8), (2.0, 0.56, 1.5), "bedding_b")
furn((6.62, FY + 0.6, 3.8), (0.08, 0.7, 1.55), "wood", solid=False)
furn((4.1, FY + 0.4, 4.85), (0.9, 0.8, 0.5), "wood")                                      # dresser
# kitchen and its table, the back door to the porch
furn((-0.03, FY + 0.45, -2.3), (0.6, 0.9, 3.2), "cabinet")
furn((-0.03, FY + 0.92, -2.3), (0.64, 0.04, 3.24), "wood", solid=False)
furn((-0.0, FY + 0.94, -1.5), (0.45, 0.02, 0.5), "steel", solid=False)
furn((2.4, FY + 0.45, -4.9), (1.5, 0.9, 0.6), "cabinet")                                  # under the back window
furn((3.0, FY + 0.85, -2.65), (0.65, 1.7, 0.6), "white")                                   # icebox between the two doors
furn((1.6, FY + 0.38, -1.6), (1.2, 0.76, 0.8), "wood")
for xx in (1.05, 2.15):
    furn((xx, FY + 0.23, -1.6), (0.4, 0.46, 0.4), "door", solid=False)
b.box((0.7 + 0.55 + 0.03, FY + 1.08, N + T + 0.55), (0.05, 2.14, 1.04), m["door"])     # back door open against the wall
# back bedroom
furn((5.8, FY + 0.25, -0.35), (1.9, 0.5, 1.1), "bedding")
furn((6.4, FY + 0.6, -1.7), (0.6, 1.0, 0.5), "wood")
# bath
furn((5.9, FY + 0.3, -4.55), (1.5, 0.6, 0.75), "white")
furn((4.0, FY + 0.42, -4.95), (0.5, 0.84, 0.4), "white")

for lx, lz in ((-5.2, 3.2), (-5.0, -0.6), (-5.4, -3.9), (1.6, 2.6), (5.1, 2.8), (1.6, -2.2), (5.1, -0.8)):
    b.box((lx, CEIL - 0.06, lz), (0.32, 0.12, 0.32), m["sash"])

# ---- back: a concrete stoop for the hall, a two-storey wooden porch for the east home ---------
b.box((-2.27, (FY - 0.6) / 2, N - 0.6), (1.6, FY + 0.6, 1.2), m["concrete"], solid=True)
steps(-2.27, N - 1.2, -1, 1.4, FY, 2)
b.slab([(-3.1, N - 0.9), (-1.44, N - 0.9), (-1.44, N), (-3.1, N)], DH + 0.2, DH + 0.6, m["roof"],
       bottom_y=[DH + 0.2, DH + 0.2, DH + 0.45, DH + 0.45], top_y=[DH + 0.27, DH + 0.27, DH + 0.52, DH + 0.52])
RX0, RX1, RD_ = -0.1, 4.5, 2.2
RZ0 = N - RD_
b.box(((RX0 + RX1) / 2, FY - 0.05, (RZ0 + N) / 2), (RX1 - RX0, 0.1, RD_), m["deck"], solid=True)
b.box(((RX0 + RX1) / 2, UP - 0.05, (RZ0 + N) / 2), (RX1 - RX0, 0.12, RD_), m["deck"], solid=True)
for px in (RX0 + 0.08, 1.9, RX1 - 0.08):
    b.box((px, (EAVES - 0.3 - 0.3) / 2, RZ0 + 0.08), (0.14, EAVES - 0.3 + 0.3, 0.14), m["wood"], solid=True)
for px in (RX0 + 0.08, RX1 - 0.08):
    b.box((px, (EAVES - 0.3 - 0.3) / 2, N - 0.08), (0.14, EAVES - 0.3 + 0.3, 0.14), m["wood"], solid=True)
for x0, x1, z0, z1 in ((RX0, RX1, RZ0, RZ0 + 0.1), (RX0, RX0 + 0.1, RZ0, N), (RX1 - 0.1, RX1, RZ0, N)):
    b.box(((x0 + x1) / 2, UP + 0.95, (z0 + z1) / 2), (x1 - x0, 0.08, z1 - z0), m["wood"], solid=True)
    n = int(max(x1 - x0, z1 - z0) / 0.16)
    for k in range(1, n):
        if x1 - x0 > z1 - z0:
            b.box((x0 + k * (x1 - x0) / n, UP + 0.48, (z0 + z1) / 2), (0.04, 0.86, 0.04), m["wood"])
        else:
            b.box(((x0 + x1) / 2, UP + 0.48, z0 + k * (z1 - z0) / n), (0.04, 0.86, 0.04), m["wood"])
b.box(((RX0 + RX1) / 2, (FY - 0.1) / 2, RZ0 + 0.02), (RX1 - RX0, FY - 0.1, 0.03), m["dark"])     # lattice skirt
# the ground deck's rail on the west; steps down on its east end into the yard
b.box((RX0 + 0.05, FY + 0.9, (RZ0 + N) / 2), (0.08, 0.07, RD_), m["wood"], solid=True)
b.box(((RX0 + 2.2) / 2, FY + 0.9, RZ0 + 0.05), (2.2 - RX0, 0.07, 0.08), m["wood"], solid=True)
steps((RZ0 + N) / 2 - 0.2, RX1, 1, 1.4, FY, 2, along="x", mat="deck")
b.slab([(RX0 - 0.2, RZ0 - 0.25), (RX1 + 0.2, RZ0 - 0.25), (RX1 + 0.2, N), (RX0 - 0.2, N)], EAVES - 0.3, EAVES + 0.1, m["roof"], solid=True,
       bottom_y=[EAVES - 0.3, EAVES - 0.3, EAVES - 0.05, EAVES - 0.05], top_y=[EAVES - 0.22, EAVES - 0.22, EAVES + 0.03, EAVES + 0.03])
door_frame("x", N + T / 2, -1, 0.7, 1.1, FY, DH, m["trim"])
# a clothesline post and two bins by the stoop
b.box((-5.5, 0.55, N - 0.45), (0.5, 1.1, 0.55), m["door"], solid=True)
b.box((-4.9, 0.5, N - 0.45), (0.5, 1.0, 0.55), m["steel"], solid=True)
b.seen.lathe((-6.4, -(N - 3.2)), [(-0.3, 0.05), (2.1, 0.05), (2.12, 0.0)], 6, m["steel"])

b.done(
    "Oxgate fourplex: 14.0 x 11.0 m, two storeys of brick and shingle under a hipped roof with an off-centre "
    "gable dormer; a shared entry porch west of the middle, a side bay on the west, a chimney on the east and a "
    "two-storey back porch. The stair hall and both ground-floor homes (a one-bedroom and a two-bedroom) can be "
    "walked into; upstairs is shut. Floor top 0.50; zero at the middle of the walls on the ground, front to +z.",
    shots=(("front", 25, 13), ("back", 205, 13)),
)
