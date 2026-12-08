"""The mill village's church, walked into (item 218; walaby, 2026-12-07: "I would like an
interior on the church at the old mill, please"). A kind of white frame country church, not any
real one: nothing named or lettered.

Run with:  python art/build.py mill_church
Writes mods/base/models/mill_church.glb and its record to art/data/.

The tower and the nave in one model, so the way in is seamless: the tower's double door (open,
its leaves turned back) gives on a small porch under the tower, and an opening in the nave's
west wall on the nave. The nave is one room 15 m long and 9 wide under a flat boarded ceiling
at the eaves: a centre aisle with a runner, seven rows of pews either side (each row's gap wide
enough to walk into and sit), a side aisle by each wall, the chancel one step up at the far end
with the altar and a cross, the pulpit at the chancel's north corner and a lectern at its south.
Four tall windows each side and a big one over the altar, their glass pale and lit (they glow a
little, so the room reads as lit by day from inside); four lamps hang where the village puts its
lights (core/blocks/village.gd, "lights"). The tower is closed above the porch's ceiling; a spire
on it.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the front (the tower's
door) to the south (+z). Zero on the ground at the floor's level, in the middle of the whole
footprint (9 x 20 m). The village turns it to face its street. The places the check walks to
(tools/mill_place.gd) are DOOR_Z, ALTAR, the pews' rows and the lights; keep them in step.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#f0ece2", "board_line": "#d6d0c2", "trim": "#fbf8f1", "roof": "#4a4f57", "glass": "#e4ecef",
    "dark": "#1c1a18", "floor": "#7f6244", "pew": "#5e4029", "pew_end": "#4c331f", "runner": "#7a2a26",
    "altar": "#6a4a30", "cloth": "#f4f1ea", "brass": "#b8913a", "footing": "#7d776c", "plaster": "#ebe6da",
    "beam": "#5a4330", "iron": "#3b3d3f", "lamp": "#f6e8c4",
}

oc.reset()
m = {role: oc.mat(role, c, rough=0.3 if role in ("glass", "brass") else 0.9) for role, c in COLOURS.items()}
# The glass glows a little: from inside, the windows read as lit by day.
for role, strength in (("glass", 0.9), ("lamp", 2.0)):
    bsdf = m[role].node_tree.nodes.get("Principled BSDF")
    for name in ("Emission Color", "Emission"):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = (0.86, 0.88, 0.84, 1.0) if role == "glass" else (1.0, 0.85, 0.6, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = strength

b = Build("mill_church")

NW = 9.0                            # the nave's width (x)
NB, NF = -10.0, 5.0                 # the nave's back (the chancel end) and front (the tower) z
TW = 5.0                            # the tower's width and depth
TF = 10.0                           # the tower's front (the door) z
T = 0.2                             # a frame wall's thickness
EAVES = 6.5
RISE = 3.5                          # the nave roof's ridge over the eaves (10 m)
TT = 14.0                           # the tower's top, under the spire
SPIRE = 5.5
PORCH = 3.6                         # the porch's ceiling under the tower
DOOR = (0.0, 1.6, 2.8)              # the tower's door: x, width, head
ARCH = (0.0, 1.8, 3.0)              # the opening from the porch into the nave: x, width, head
DOOR_Z = TF
WINDOWS = (-8.2, -5.0, -1.6, 1.9)   # the nave's side windows, z
WIN_W, WIN_SILL, WIN_HEAD = 1.0, 1.3, 4.3
EAST_WIN = (0.0, 1.6, 2.4, 5.4)     # over the altar: x, width, sill, head
IW, IE, IN, IS = -NW / 2 + T, NW / 2 - T, NB + T, NF - T     # the nave's inner faces
CHANCEL_Z, CHANCEL_H = -7.0, 0.3    # the chancel's step (its front edge) and height
ALTAR = (0.0, -9.35, 2.2, 0.9, 1.0)  # x, z, width, depth, height: on the chancel, against the east wall (no gap behind it
                                     # narrower than a body to be dropped into: item 218)
PEW_X = (0.8, 3.4)                  # a pew from the aisle's edge to the side aisle's (each side)
PEW_ROWS = [3.0 - 1.3 * k for k in range(7)]   # each pew's seat front, z
PEW_SEAT, PEW_DEEP, PEW_BACK = 0.44, 0.45, 0.97
PULPIT = (-3.3, -6.1, 1.0, 1.15)    # x, z, side, height
LECTERN = (3.0, -6.3)
LIGHTS = ((0.0, 5.3, -6.5), (0.0, 5.3, -2.0), (0.0, 5.3, 2.5), (0.0, 3.0, 7.5))

# --- Footings (they hide a falling bank) and floors.
b.box((0, -0.75, (NB + NF) / 2), (NW + 0.3, 1.5, NF - NB + 0.3), m["footing"], solid=True)
b.box((0, -0.75, (NF + TF) / 2), (TW + 0.3, 1.5, TF - NF + 0.3), m["footing"], solid=True)
b.box((0, 0.01, (NB + NF) / 2), (NW - 2 * T, 0.02, NF - NB - 2 * T), m["floor"])
b.box((0, 0.01, (NF + TF) / 2), (TW - 2 * T, 0.02, TF - NF - T), m["floor"])
b.box((DOOR[0], 0.05, TF + 0.4), (DOOR[1] + 0.8, 0.1, 0.8), m["footing"])       # the step (low: walked over)

# --- The nave's walls: the sides with their windows, the back with the east window, the front
# (shared with the tower) with the opening from the porch.
side_gaps = [(z, WIN_W, WIN_SILL, WIN_HEAD) for z in WINDOWS]
for x in (-NW / 2 + T / 2, NW / 2 - T / 2):
    b.wall("z", x, NB + T, NF - T, EAVES, m["boards"], gaps=side_gaps, thick=T)
b.wall("x", NB + T / 2, -NW / 2, NW / 2, EAVES, m["boards"], gaps=[EAST_WIN], thick=T)
b.wall("x", NF - T / 2, -NW / 2, NW / 2, EAVES, m["boards"], gaps=[(ARCH[0], ARCH[1], 0.0, ARCH[2])], thick=T)
# Clapboard lines outside, every 0.3 m, broken at the windows.
for i in range(1, int(EAVES / 0.3)):
    y = 0.3 * i
    for x in (-NW / 2 - 0.01, NW / 2 + 0.01):
        cuts = sorted((z - WIN_W / 2 - 0.1, z + WIN_W / 2 + 0.1) for z in WINDOWS if WIN_SILL - 0.1 < y < WIN_HEAD + 0.1)
        u = NB
        for c0, c1 in cuts + [(NF, NF)]:
            if c0 > u:
                b.box((x, y, (u + c0) / 2), (0.02, 0.02, c0 - u), m["board_line"])
            u = max(u, c1)
    if not (EAST_WIN[2] - 0.1 < y < EAST_WIN[3] + 0.1):
        b.box((0, y, NB - 0.01), (NW, 0.02, 0.02), m["board_line"])
    else:
        for s in (-1, 1):
            w = NW / 2 - EAST_WIN[1] / 2 - 0.1
            b.box((s * (NW / 2 - w / 2), y, NB - 0.01), (w, 0.02, 0.02), m["board_line"])
for x in (-NW / 2, NW / 2):                                 # corner boards
    for z in (NB, NF):
        b.box((x, EAVES / 2, z), (0.22, EAVES, 0.22), m["trim"])
# The windows: glass (solid where it stands, so nobody walks through it), a frame, a sill.
for x, out in ((-NW / 2 + T / 2, -1), (NW / 2 - T / 2, 1)):
    for z in WINDOWS:
        yc = (WIN_SILL + WIN_HEAD) / 2
        b.box((x, yc, z), (0.04, WIN_HEAD - WIN_SILL, WIN_W), m["glass"])
        b.hit((x, yc, z), (0.1, WIN_HEAD - WIN_SILL, WIN_W))
        for y in (WIN_SILL + 1.0, WIN_SILL + 2.0):                 # glazing bars
            b.box((x, y, z), (0.06, 0.04, WIN_W), m["trim"])
        b.box((x, yc, z), (0.06, WIN_HEAD - WIN_SILL, 0.04), m["trim"])
        for side in (-1, 1):
            b.box((x + side * 0.12, WIN_SILL - 0.04, z), (0.06, 0.08, WIN_W + 0.2), m["trim"])     # sills, inside and out
            b.box((x + side * 0.12, (WIN_SILL + WIN_HEAD) / 2, z - WIN_W / 2 - 0.05), (0.04, WIN_HEAD - WIN_SILL + 0.1, 0.1), m["trim"])
            b.box((x + side * 0.12, (WIN_SILL + WIN_HEAD) / 2, z + WIN_W / 2 + 0.05), (0.04, WIN_HEAD - WIN_SILL + 0.1, 0.1), m["trim"])
        b.box((x + out * 0.12, WIN_HEAD + 0.25, z), (0.04, 0.5, WIN_W + 0.3), m["trim"])     # a pediment board over it, outside
ex, ew, es, eh = EAST_WIN
b.box((ex, (es + eh) / 2, NB + T / 2), (ew, eh - es, 0.04), m["glass"])
b.hit((ex, (es + eh) / 2, NB + T / 2), (ew, eh - es, 0.1))
b.box((ex, (es + eh) / 2, NB + T / 2), (0.05, eh - es, 0.06), m["trim"])
for y in (es + 1.0, es + 2.0):
    b.box((ex, y, NB + T / 2), (ew, 0.04, 0.06), m["trim"])
for side in (-1, 1):
    b.box((ex, es - 0.04, NB + T / 2 + side * 0.12), (ew + 0.2, 0.08, 0.06), m["trim"])
# The flat boarded ceiling at the eaves (solid), tie beams under it, the roof.
b.box((0, EAVES - 0.1, (NB + NF) / 2), (NW - 2 * T, 0.2, NF - NB - 2 * T), m["plaster"], solid=True)
z = NB + 1.5
while z < NF - 0.5:
    b.box((0, EAVES - 0.32, z), (NW - 2 * T, 0.24, 0.2), m["beam"])
    z += 2.5
b.gable((0, EAVES, (NB + NF) / 2), (NW + 0.6, NF - NB + 0.6), RISE, m["roof"], ridge="z", ends=m["boards"])

# --- The tower: its sides and front from the ground to its top, the door; its back over the
# nave's roof; the porch's ceiling; louvres in the belfry; the spire.
for x in (-TW / 2 + T / 2, TW / 2 - T / 2):
    b.wall("z", x, NF, TF - T, TT, m["boards"], thick=T)
b.wall("x", TF - T / 2, -TW / 2, TW / 2, TT, m["boards"], gaps=[(DOOR[0], DOOR[1], 0.0, DOOR[2])], thick=T)
b.wall("x", NF + T / 2, -TW / 2, TW / 2, TT, m["boards"], bottom=EAVES, thick=T)
b.box((0, PORCH + 0.1, (NF + TF) / 2), (TW - 2 * T, 0.2, TF - NF - T), m["plaster"], solid=True)
for i in range(1, int(TT / 0.3)):
    y = 0.3 * i
    for x in (-TW / 2 - 0.01, TW / 2 + 0.01):
        if not (10.3 < y < 12.7):
            b.box((x, y, (NF + TF) / 2), (0.02, 0.02, TF - NF), m["board_line"])
    if not (10.3 < y < 12.7) and not (y < DOOR[2] + 0.1):
        b.box((0, y, TF + 0.01), (TW, 0.02, 0.02), m["board_line"])
for x in (-TW / 2, TW / 2):
    b.box((x, TT / 2, TF), (0.22, TT, 0.22), m["trim"])
    b.box((x, (TT + EAVES) / 2, NF), (0.22, TT - EAVES, 0.22), m["trim"])
for face, at in (("x", TF + 0.02), ("x", NF - 0.02), ("z", -TW / 2 - 0.02), ("z", TW / 2 + 0.02)):     # the belfry's louvres
    for k in range(6):
        y = 10.5 + k * 0.38
        if face == "x":
            b.box((0, y, at), (1.4, 0.08, 0.06), m["dark"])
        else:
            b.box((at, y, (NF + TF) / 2), (0.06, 0.08, 1.4), m["dark"])
    if face == "x":
        b.box((0, 11.5, at - 0.01 if at > 0 else at + 0.01), (1.6, 2.4, 0.02), m["iron"])
    else:
        b.box((at - 0.01 if at > 0 else at + 0.01, 11.5, (NF + TF) / 2), (0.02, 2.4, 1.6), m["iron"])
b.box((0, TT + 0.1, (NF + TF) / 2), (TW + 0.4, 0.2, TF - NF + 0.4), m["trim"])      # the cornice
tz = -(NF + TF) / 2                 # (Blender's y is the game's -z)
b.seen.prism((0, tz, TT + 0.2, TW + 0.2, TW + 0.2), (0, tz, TT + 0.2 + SPIRE, 0.08, 0.08), m["roof"])
b.solid.prism((0, tz, TT + 0.2, TW + 0.2, TW + 0.2), (0, tz, TT + 0.2 + SPIRE, 0.08, 0.08), b.first)
b.box((0, TT + SPIRE + 0.5, (NF + TF) / 2), (0.06, 0.8, 0.06), m["iron"])          # the finial
# The door: trim round it, its two leaves standing open against the porch's front wall.
for x in (-DOOR[1] / 2 - 0.08, DOOR[1] / 2 + 0.08):
    b.box((DOOR[0] + x, DOOR[2] / 2, TF + 0.02), (0.16, DOOR[2], 0.06), m["trim"])
b.box((DOOR[0], DOOR[2] + 0.15, TF + 0.03), (DOOR[1] + 0.5, 0.3, 0.08), m["trim"])
b.box((DOOR[0], DOOR[2] + 0.55, TF + 0.03), (DOOR[1] + 0.1, 0.5, 0.04), m["trim"])     # a pointed board over it
for s in (-1, 1):
    b.box((DOOR[0] + s * (DOOR[1] / 2 + 0.03), DOOR[2] / 2 - 0.05, TF - T - 0.4), (0.06, DOOR[2] - 0.1, 0.78), m["pew_end"], solid=True)
# The arch into the nave: trim on both faces.
for zf in (NF + 0.01, NF - T - 0.01):
    for x in (-ARCH[1] / 2 - 0.07, ARCH[1] / 2 + 0.07):
        b.box((x, ARCH[2] / 2, zf), (0.14, ARCH[2], 0.04), m["trim"])
    b.box((0, ARCH[2] + 0.07, zf), (ARCH[1] + 0.28, 0.14, 0.04), m["trim"])

# --- Inside the nave.
# The runner down the centre aisle, to the chancel's step.
b.box((0, 0.025, (CHANCEL_Z + IS) / 2), (1.2, 0.01, IS - CHANCEL_Z - 0.2), m["runner"])
# The chancel, one step up across the far end; its rail's two posts either side of the way up.
b.box((0, CHANCEL_H / 2, (IN + CHANCEL_Z) / 2), (IE - IW, CHANCEL_H, CHANCEL_Z - IN), m["floor"], solid=True)
b.box((0, CHANCEL_H + 0.006, (IN + CHANCEL_Z) / 2 - 0.4), (2.4, 0.01, CHANCEL_Z - IN - 1.2), m["runner"])
for s in (-1, 1):
    b.box((s * 2.4, CHANCEL_H + 0.45, CHANCEL_Z - 0.15), (2.2, 0.06, 0.08), m["altar"])            # the rail (low, its middle open)
    for x in (s * 1.35, s * 3.45):
        b.box((x, CHANCEL_H + 0.22, CHANCEL_Z - 0.15), (0.08, 0.44, 0.08), m["altar"], solid=True)
# The altar on the chancel, its cloth, a brass cross and two candlesticks.
ax, az, aw, ad, ah = ALTAR
b.box((ax, CHANCEL_H + ah / 2, az), (aw, ah, ad), m["altar"], solid=True)
b.box((ax, CHANCEL_H + ah + 0.01, az), (aw + 0.1, 0.02, ad + 0.1), m["cloth"])
b.box((ax, CHANCEL_H + ah - 0.25, az + ad / 2 + 0.03), (aw * 0.6, 0.5, 0.02), m["cloth"])
b.box((ax, CHANCEL_H + ah + 0.35, az - 0.2), (0.05, 0.7, 0.05), m["brass"])
b.box((ax, CHANCEL_H + ah + 0.5, az - 0.2), (0.32, 0.05, 0.05), m["brass"])
for s in (-1, 1):
    b.box((ax + s * 0.75, CHANCEL_H + ah + 0.15, az - 0.15), (0.06, 0.3, 0.06), m["brass"])
    b.box((ax + s * 0.75, CHANCEL_H + ah + 0.36, az - 0.15), (0.03, 0.12, 0.03), m["cloth"])
# The pews: each a seat and a back (solid), an end board at each end.
for zf in PEW_ROWS:
    for s in (-1, 1):
        x0, x1 = s * PEW_X[0], s * PEW_X[1]
        xm, xl = (x0 + x1) / 2, abs(x1 - x0)
        b.box((xm, PEW_SEAT / 2, zf + PEW_DEEP / 2), (xl, PEW_SEAT, PEW_DEEP), m["pew"], solid=True, seen=False)
        b.box((xm, PEW_SEAT - 0.03, zf + PEW_DEEP / 2), (xl, 0.06, PEW_DEEP), m["pew"])
        b.box((xm, PEW_SEAT * 0.45, zf + PEW_DEEP - 0.04), (xl, PEW_SEAT * 0.9, 0.04), m["pew"])
        b.box((xm, (PEW_SEAT + PEW_BACK) / 2, zf + PEW_DEEP + 0.03), (xl, PEW_BACK - PEW_SEAT, 0.06), m["pew"], solid=True)
        for xe in (x0, x1):
            b.box((xe, PEW_BACK / 2 + 0.02, zf + PEW_DEEP / 2 + 0.02), (0.06, PEW_BACK + 0.04, PEW_DEEP + 0.12), m["pew_end"])
        b.box((xm, PEW_SEAT + 0.42, zf + PEW_DEEP + 0.1), (xl, 0.04, 0.12), m["pew_end"])         # the hymn-book shelf
# The pulpit: a panelled drum on the nave's floor by the chancel's north corner, two steps up behind it.
px, pz, pw, ph = PULPIT
b.box((px, 0.25, pz), (pw, 0.5, pw), m["altar"], solid=True)
b.box((px, 0.5 + (ph - 0.5) / 2, pz), (pw, ph - 0.5, pw), m["altar"], solid=True)
b.box((px, ph + 0.03, pz), (pw + 0.1, 0.06, pw + 0.1), m["pew_end"])
b.box((px + 0.25, ph + 0.15, pz + 0.2), (0.4, 0.04, 0.3), m["cloth"])                   # the book on it
for k, h in enumerate((0.18, 0.36)):
    b.box((px - pw / 2 - 0.25 + 0.0 * k, h / 2, pz - 0.15 * k), (0.5, h, 0.7), m["pew_end"], solid=True)
# The lectern: a post and a sloped desk.
lx, lz = LECTERN
b.box((lx, 0.55, lz), (0.12, 1.1, 0.12), m["altar"], solid=True)
b.box((lx, 0.04, lz), (0.5, 0.08, 0.5), m["altar"])
b.beam((lx, 1.12, lz - 0.2), (lx, 1.28, lz + 0.2), 0.55, 0.04, m["altar"])
# Lamps hanging from the ceiling, where the village puts its lights.
for x, y, z in LIGHTS:
    top = PORCH if z > NF else EAVES - 0.2
    b.box((x, (top + y + 0.1) / 2, z), (0.02, top - y - 0.1, 0.02), m["iron"])
    b.box((x, y, z), (0.36, 0.2, 0.36), m["lamp"])
    b.box((x, y + 0.14, z), (0.44, 0.06, 0.44), m["iron"])

b.done("The mill village's church: white frame, a tower with a spire before a nave 15 x 9 m; walked into through the tower's open door "
       "and the porch under it: pews either side of an aisle, the chancel one step up with the altar, a pulpit, a lectern, tall windows "
       "lit by day. Zero on the ground at the floor's level in the middle of the footprint; the front (the door) to +z. "
       "Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 22), ("back", 200, 22)))
