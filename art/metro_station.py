"""The metro's under station, South Ditch (DEVLOG Iteration 228, the metro, Part 5 and P2;
L4's markers, Iteration 259). Two models, both measured in the station's own space: zero on the
rail's floor in the middle of the hall, +z along the line, +x to its right, y up.

  station_hall   the hall under the land: 80 m long, 20.4 m wide inside, 5 m clear. Two side
                 platforms 6 m wide and 1 m high (their edges 4.2 m from the middle, as L4's
                 stand-in), a ramp down at each end and 2 m of floor past its foot, the two
                 tracks between them, the end walls round the line's box (8.4 m wide, 4.5 m
                 clear), the roof open over the stair, a dark board on each side wall, benches,
                 light panels and a yellow edge line. Solid: the floor, platforms, ramps, walls,
                 roof and benches.
  station_stair  the way down: a straight stair at 1 in 2 (40 steps of 0.16 m) on the back of
                 the right-hand platform, from its top (1 m) up to the street (DROP), between
                 walls; the well's walls up through the land; at the street a surround 0.6 m
                 thick that reaches 1.5 m past the hole on every side, railings round the well
                 on three sides and a plain post with a blank roundel. Drawn as steps, solid as
                 one ramp under them (art/MODELLING.md, "Stairs are drawn as steps").

The numbers the game reads (the markers, the drop and the stair) are written into
mods/base/blocks/station_under.tscn by hand from the same constants: change both together.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

DROP = 7.4              # the street over the rails at South Ditch (Iteration 237's region: rail floor 0.5, land 7.9)
HALL_W, HALL_C, HALL_L = 20.4, 5.0, 80.0
WALL, ROOF = 0.3, 0.5
EDGE, PLAT_W, PLAT_H = 4.2, 6.0, 1.0
END_RAMP, END_CLEAR = 4.0, 2.0
BOX_W, BOX_C = 8.4, 4.5
TRACK_APART, GAUGE = 3.6, 1.435
STAIR_X0, STAIR_X1 = 7.2, 10.2          # on the back half of the +x platform
STAIR_Z0, SLOPE = 8.0, 0.5
STAIR_Z1 = STAIR_Z0 + (DROP - PLAT_H) / SLOPE      # 20.8
MARGIN, PAST = 1.2, 1.5                  # the hole round the stair, and the surround past the hole
SURROUND = 0.6

COLOURS = {
    "concrete": "#8f8c85", "concrete_dark": "#5e5c58", "tile": "#d8d3c4", "tile_band": "#2f6f6a",
    "floor": "#7a776f", "edge": "#d9b23a", "bed": "#3d3a35", "rail": "#77767a", "sleeper": "#4a4038",
    "board": "#15181a", "board_frame": "#3a3f44", "bench": "#5a4532", "steel": "#4c5156",
    "light": "#f3efe0", "step": "#9c988f", "nosing": "#c9a634", "paving": "#9b968c", "rail_hand": "#2c3a36",
    "roundel": "#2f6f6a",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("rail", "steel", "rail_hand", "tile") else 0.9)
            for role, colour in COLOURS.items()}


# ---------------------------------------------------------------------------------------
m = start()
h = Build("station_hall")
W = HALL_W / 2
L = HALL_L / 2
FLAT = L - END_RAMP - END_CLEAR          # 34: the platforms' flat top runs to here
# the floor and the track bed
h.box((0, -0.15, 0), (HALL_W + WALL * 2, 0.3, HALL_L), m["floor"], solid=True)
h.box((0, 0.01, 0), (BOX_W, 0.02, HALL_L), m["bed"])
for t in (-TRACK_APART / 2, TRACK_APART / 2):
    for r in (-GAUGE / 2, GAUGE / 2):
        h.box((t + r, 0.075, 0), (0.07, 0.15, HALL_L), m["rail"])
    z = -L + 0.4
    while z < L:
        h.box((t, 0.03, z), (2.4, 0.06, 0.22), m["sleeper"])
        z += 0.8
# the platforms, each with a ramp down at each end
for s in (-1, 1):
    x = s * (EDGE + PLAT_W / 2)
    h.box((x, PLAT_H / 2, 0), (PLAT_W, PLAT_H, FLAT * 2), m["concrete"], solid=True)
    h.box((x, PLAT_H + 0.01, 0), (PLAT_W, 0.02, FLAT * 2), m["tile"])
    h.box((s * (EDGE + 0.3), PLAT_H + 0.02, 0), (0.5, 0.02, FLAT * 2), m["edge"])         # the yellow line at the edge
    h.box((s * (EDGE + 0.02), PLAT_H / 2, 0), (0.04, PLAT_H, FLAT * 2), m["concrete_dark"])  # the face over the track
    for e in (-1, 1):
        x0, x1 = sorted((s * EDGE, s * (EDGE + PLAT_W)))
        z0, z1 = sorted((e * FLAT, e * (FLAT + END_RAMP)))
        hi_z = e * FLAT
        tops = [PLAT_H if abs(zz - hi_z) < 0.01 else 0.0 for (xx, zz) in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        h.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0.0, PLAT_H, m["concrete"], solid=True, top_y=tops)
# the side walls, tiled with a band, and the end walls round the box's opening
for s in (-1, 1):
    h.box((s * (W + WALL / 2), HALL_C / 2, 0), (WALL, HALL_C, HALL_L), m["tile"], solid=True)
    h.box((s * (W - 0.02), 2.4, 0), (0.04, 0.35, HALL_L - 0.2), m["tile_band"])
for e in (-1, 1):
    z = e * (L + WALL / 2)
    for s in (-1, 1):
        x0, x1 = BOX_W / 2, W + WALL
        h.box((s * (x0 + x1) / 2, HALL_C / 2, z), (x1 - x0, HALL_C, WALL), m["tile"], solid=True)
    h.box((0, (BOX_C + HALL_C) / 2, z), (BOX_W, HALL_C - BOX_C, WALL), m["concrete_dark"], solid=True)
# the roof, open over the stair (x STAIR_X0 - WALL .. STAIR_X1 + WALL, z STAIR_Z0 - WALL .. STAIR_Z1)
RX0, RX1 = STAIR_X0 - WALL, W + WALL
RZ0, RZ1 = STAIR_Z0 - WALL, STAIR_Z1
ry = HALL_C + ROOF / 2
h.box(((-W - WALL + RX0) / 2, ry, 0), (RX0 + W + WALL, ROOF, HALL_L + WALL * 2), m["concrete_dark"], solid=True)
h.box(((RX0 + RX1) / 2, ry, (-L - WALL + RZ0) / 2), (RX1 - RX0, ROOF, RZ0 + L + WALL), m["concrete_dark"], solid=True)
h.box(((RX0 + RX1) / 2, ry, (RZ1 + L + WALL) / 2), (RX1 - RX0, ROOF, L + WALL - RZ1), m["concrete_dark"], solid=True)
# light panels under the roof, over each platform
for s in (-1, 1):
    z = -FLAT + 2.0
    while z < FLAT:
        if not (s > 0 and RZ0 - 1.0 < z < RZ1 + 1.0):
            h.box((s * (EDGE + 2.0), HALL_C - 0.05, z), (0.5, 0.06, 2.4), m["light"])
        z += 4.0
# the boards, one on each side wall, a quarter of the way along (the board markers' places)
for s in (-1, 1):
    h.box((s * (W - 0.05), PLAT_H + 2.4, -HALL_L / 4), (0.06, 0.8, 2.2), m["board_frame"])
    h.box((s * (W - 0.09), PLAT_H + 2.4, -HALL_L / 4), (0.02, 0.6, 2.0), m["board"])
# benches against the side walls
for s in (-1, 1):
    for z in (-24.0, -6.0, 26.0) if s > 0 else (-24.0, -6.0, 8.0, 26.0):
        h.box((s * (W - 0.35), PLAT_H + 0.45, z), (0.45, 0.06, 2.0), m["bench"], solid=True)
        for dz in (-0.8, 0.8):
            h.box((s * (W - 0.35), PLAT_H + 0.21, z + dz), (0.06, 0.42, 0.06), m["steel"])
h.done("South Ditch's hall: 80 m long, 20.4 m wide, 5 m clear, two side platforms 6 m wide at 1 m, the edges 4.2 m "
       "from the middle. Zero on the rail's floor in the middle; +z along the line. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 2.0, 0)))


# ---------------------------------------------------------------------------------------
m = start()
st = Build("station_stair")
SX = (STAIR_X0 + STAIR_X1) / 2
SW = STAIR_X1 - STAIR_X0
RUN = STAIR_Z1 - STAIR_Z0
# the steps, drawn; one ramp under them, solid (its top through the steps' nosings)
n = int(round((DROP - PLAT_H) / 0.16))
rise, going = (DROP - PLAT_H) / n, RUN / n
for i in range(n):
    z0 = STAIR_Z0 + i * going
    top = PLAT_H + (i + 1) * rise
    st.box((SX, (PLAT_H + top) / 2 - 0.0, z0 + going / 2), (SW, top - PLAT_H + 0.02, going), m["step"])
    st.box((SX, top + 0.005, z0 + 0.04), (SW, 0.01, 0.06), m["nosing"])
# the ramp's solid: a slab whose top runs from (z0, PLAT_H) to (z1, DROP), half a step under the nosings
st.slab([(STAIR_X0, STAIR_Z0), (STAIR_X1, STAIR_Z0), (STAIR_X1, STAIR_Z1), (STAIR_X0, STAIR_Z1)], PLAT_H - 0.3, DROP, m["step"],
        solid=True, seen=False, top_y=[PLAT_H, PLAT_H, DROP, DROP])
# the walls either side, from the platform up to the street, and the end wall over the stair's foot
for x in (STAIR_X0 - WALL / 2, STAIR_X1 + WALL / 2):
    lo = PLAT_H if x < SX else 0.0
    # the front wall leaves the foot of the stair open to the platform for its first 1.5 m
    za = STAIR_Z0 + (1.5 if x < SX else 0.0)
    st.box((x, (lo + DROP - SURROUND) / 2, (za + STAIR_Z1) / 2), (WALL, DROP - SURROUND - lo, STAIR_Z1 - za), m["tile"], solid=True)
st.box((SX, (HALL_C + DROP - SURROUND) / 2, STAIR_Z0 - WALL / 2), (SW + WALL * 2, DROP - SURROUND - HALL_C, WALL), m["tile"], solid=True)
# a handrail along each wall, at 0.9 m over the nosings
for x in (STAIR_X0 + 0.08, STAIR_X1 - 0.08):
    st.beam((x, PLAT_H + 0.9, STAIR_Z0), (x, DROP + 0.9, STAIR_Z1), 0.05, 0.05, m["rail_hand"])
# the surround at the street: the hole plus PAST on every side, less the well
HX0, HX1 = STAIR_X0 - MARGIN - PAST, STAIR_X1 + MARGIN + PAST
HZ0, HZ1 = STAIR_Z0 - MARGIN - PAST, STAIR_Z1 + MARGIN + PAST
WX0, WX1, WZ0 = STAIR_X0 - WALL, STAIR_X1 + WALL, STAIR_Z0 - WALL
ys = DROP - SURROUND / 2
for (x0, x1, z0, z1) in ((HX0, WX0, HZ0, HZ1), (WX1, HX1, HZ0, HZ1), (WX0, WX1, HZ0, WZ0), (STAIR_X0, STAIR_X1, STAIR_Z1, HZ1),
                         (WX0, STAIR_X0, STAIR_Z1, HZ1), (STAIR_X1, WX1, STAIR_Z1, HZ1)):
    st.box(((x0 + x1) / 2, ys, (z0 + z1) / 2), (x1 - x0, SURROUND, z1 - z0), m["paving"], solid=True)
# the well's kerb and railings on three sides (the top end is the way in)
for (a, b) in (((WX0, WZ0), (WX0, STAIR_Z1)), ((WX1, WZ0), (WX1, STAIR_Z1)), ((WX0, WZ0), (WX1, WZ0))):
    st.beam((a[0], DROP + 0.075, a[1]), (b[0], DROP + 0.075, b[1]), 0.3, 0.15, m["concrete_dark"], solid=True)
    st.beam((a[0], DROP + 1.05, a[1]), (b[0], DROP + 1.05, b[1]), 0.06, 0.06, m["rail_hand"])
    st.beam((a[0], DROP + 0.6, a[1]), (b[0], DROP + 0.6, b[1]), 0.03, 0.03, m["rail_hand"])
    d = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    k = max(1, int(d / 1.6))
    for i in range(k + 1):
        f = i / k
        st.box((a[0] + (b[0] - a[0]) * f, DROP + 0.55, a[1] + (b[1] - a[1]) * f), (0.06, 1.1, 0.06), m["rail_hand"])
    st.hit(((a[0] + b[0]) / 2, DROP + 0.6, (a[1] + b[1]) / 2), (max(abs(b[0] - a[0]), 0.1), 1.2, max(abs(b[1] - a[1]), 0.1)))
# a plain post by the way in, with a blank roundel (no lettering)
px, pz = WX1 + 0.8, STAIR_Z1 + 1.2
st.box((px, DROP + 1.6, pz), (0.12, 3.2, 0.12), m["steel"], solid=True)
st.box((px, DROP + 3.0, pz), (0.08, 0.9, 0.9), m["roundel"])
st.box((px, DROP + 3.0, pz), (0.1, 0.18, 1.0), m["tile"])
st.done("South Ditch's way down: a stair at 1 in 2 from the right-hand platform (1 m) to the street (%.1f m), its well, "
        "and the surround at the street. Zero on the rail's floor in the hall's middle; +z along the line. "
        "Solid shape: 'solid-colonly'." % DROP,
        shots=(("front", 60, 25), ("back", 240, 25)), middle=bl((SX, DROP - 2.0, (STAIR_Z0 + STAIR_Z1) / 2)))
