"""The metro's under station, South Ditch (DEVLOG Iteration 228, the metro, Part 5 and P2;
L4's markers, Iteration 259). Two models, both measured in the station's own space: zero on the
rail's floor in the middle of the hall, +z along the line, +x to its right, y up.

  station_hall   the hall under the land: 80 m long, 20.4 m wide inside, 5 m clear. Two side
                 platforms 6.88 m wide and 1 m high (their edges 3.32 m from the middle: 6 cm
                 from a car's side at its doors, item 235), a ramp down at each end and 2 m of
                 floor past its foot, the two tracks between them, the end walls round the line's
                 box (8.4 m wide, 4.5 m clear), the roof open over both stairs, a dark board on
                 each side wall, benches,
                 light panels and a yellow edge line. Solid: the floor, platforms, ramps, walls,
                 roof and benches.
  station_stair  the way down: a straight stair at 1 in 2 (40 steps of 0.16 m) on the back of
                 the right-hand platform (the scene stands a second one turned half round on the
                 left-hand platform, item 235: a way up from each), from its top (1 m) up to the street (DROP), between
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

# art/megacorp_station.py (item 332) runs this file with its own name, drop and colours set first
NAME = STATION_NAME if "STATION_NAME" in globals() else "station"
TITLE = STATION_TITLE if "STATION_TITLE" in globals() else "South Ditch"
DROP = STATION_DROP if "STATION_DROP" in globals() else 7.4    # the street over the rails at South Ditch (Iteration 237's region: rail floor 0.5, land 7.9)
HALL_W, HALL_C, HALL_L = 20.4, 5.0, 80.0
WALL, ROOF = 0.3, 0.5
PLAT_H = 1.0
EDGE = 3.32             # item 235: a car's side is 3.256 m from the middle (track 1.8, half car 1.456 with its skirt), so 6 cm of gap
END_RAMP, END_CLEAR = 4.0, 2.0
BOX_W, BOX_C = 8.4, 4.5
TRACK_APART, GAUGE = 3.6, 1.435
STAIR_X0, STAIR_X1 = 7.2, 10.2          # on the back half of the +x platform
# Item 352 (walaby, 2026-12-09: "many stations in the city have stairs in the middle of the road"): South Ditch
# stands with its middle under the street it crosses, a stair up on each side of it; at 8 m from the middle the
# surround reached 1.2 m into a street's carriageway (7 m half), so the city's stair starts 12 m out (its surround
# 9.3 m out, 2.3 m clear of the kerb). Megacorp's station (art/megacorp_station.py) keeps 8 m: its own block.
STAIR_Z0 = STATION_STAIR_Z0 if "STATION_STAIR_Z0" in globals() else (12.0 if NAME == "station" else 8.0)
SLOPE = 0.5
STAIR_Z1 = STAIR_Z0 + (DROP - PLAT_H) / SLOPE      # 24.8 (20.8 for Megacorp's)
MARGIN, PAST = 1.2, 1.5                  # the hole round the stair, and the surround past the hole
SURROUND = 0.6
PLAT_W = HALL_W / 2 - EDGE              # 6.88: the platform's back stays at the hall's wall
# Item 352, the ticket hall (the city's station only; Megacorp's keeps its own security lines): beside each platform,
# behind the hall's side wall and under the street, a room at the platform's level. The stair's foot opens into it
# (a door in the stair's outer wall, its old way onto the platform closed), and from it a line of fare gates in the
# hall's wall lets you onto the platform: street, stair, ticket hall, gates, platform. The left one the same turned
# half round with the left stair (the scene's twin). Its fittings: the gates, a wall of ticket machines, a map of
# the lines, a kiosk. The scene's HallSpace is widened to take both rooms in (core/lines.gd under_at).
TICKET = STATION_TICKET if "STATION_TICKET" in globals() else (NAME == "station")
TH_X0, TH_X1 = HALL_W / 2 + WALL, HALL_W / 2 + WALL + 8.0   # 10.5 .. 18.5
TH_Z0, TH_Z1 = -6.0, STAIR_Z0 + 2.4                          # -6 .. 14.4 (under the street, whose kerbs are 7 m out)
GATE_Z0, GATE_Z1 = 2.0, 9.0                                  # the fare gates' opening in the hall's wall
DOOR_Z0, DOOR_Z1 = STAIR_Z0, STAIR_Z0 + 1.4                  # the stair's foot into the ticket hall
DOOR_H = 2.4
# Item 352, the lift (the city's station only, the right ticket hall's far corner, under the pavement: the kerb is 7 m
# out): a shaft from the ticket hall's floor up through the land to a glass box on the pavement, its door on the -x face
# at both ends (towards the stair). The car is a model of its own, moved by core/blocks/lift.gd on the trains' clock.
# mods/base/blocks/station_under.tscn's Lift node and its LiftMouth repeat these numbers: change both together.
LIFT = TICKET
LX0, LX1 = 14.6, 17.2                     # the shaft inside, across
LZ0, LZ1 = 10.6, 13.4                     # and along
LW = 0.2                                  # its walls
LD0, LD1 = 11.4, 12.6                     # the door's opening, along, on the -x face
LDH = 2.3                                 # its height
LBOX = 3.0                                # the glass box's height over the street
CAR_W, CAR_L, CAR_H = 2.4, 2.6, 2.5       # the car, outside
# Item 352, the passage between the two ticket halls (the city's station only): a stair down in each ticket hall,
# against its far wall, to a passage under the tracks (4 m wide, 2.8 m clear, its floor 3.4 m under the rails), so a
# player can go down on one side of the street and come up on the other without crossing the track. The left
# ticket hall's stair is the right's turned half round, as everything else is, and both feet open into the passage.
# It lies under dry land (the land at South Ditch is 7.4 m over the rails); the scene marks it dry all the same (item
# 354, core/dry.gd). mods/base/blocks/station_under.tscn's metadata "passage", its PassageDry nodes and its lamps
# repeat these numbers: change both together.
# Item 403 (walaby, 2026-12-10 07:59: "you seem confused on the metro stations. the turnstiles have stairs that go
# nowhere"): taken out. Its two stairs stood beside the fare gates and went down to a wall, the passage turning off at
# their feet, and they saved a walk of 4.5 m over crossing the street above (tools/fare_gates.gd, "serves"). Off
# unless a station asks for it (STATION_PASSAGE = True before running this file); the code stays for that.
PASSAGE = STATION_PASSAGE if "STATION_PASSAGE" in globals() else False
PF = PLAT_H - 4.4                          # -3.4: the passage's floor, 4.4 m under the ticket hall's (a stair of 8.8 m at 1 in 2)
PCL = 2.8                                  # its clear height: the ceiling at -0.6, under the hall's floor slab
PZ = 2.0                                   # its half width, along the line
PX = TH_X1                                 # it runs from one ticket hall's far wall to the other's
PS_X0, PS_X1 = 16.2, TH_X1                 # the stair down, against the ticket hall's far wall
PS_Z0 = -0.4                               # its foot, in the passage
PS_Z1 = PS_Z0 + (PLAT_H - PF) / SLOPE      # 8.4: its top, in the ticket hall

COLOURS = {
    "concrete": "#8f8c85", "concrete_dark": "#5e5c58", "tile": "#d8d3c4", "tile_band": "#2f6f6a",
    "floor": "#7a776f", "edge": "#d9b23a", "bed": "#3d3a35", "rail": "#77767a", "sleeper": "#4a4038",
    "board": "#15181a", "board_frame": "#3a3f44", "bench": "#5a4532", "steel": "#4c5156",
    "light": "#f3efe0", "step": "#9c988f", "nosing": "#c9a634", "paving": "#9b968c", "rail_hand": "#2c3a36",
    "roundel": "#2f6f6a", "ceiling": "#a8a49a",
    "glass": "#6f8f9c", "screen": "#16263a", "gate_lit": "#3fd07a", "map": "#efece2", "line_b": "#c0503a",
    "kiosk": "#7a3b2a", "machine": "#3b4752",
}
if "STATION_COLOURS" in globals():
    COLOURS.update(STATION_COLOURS)


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("rail", "steel", "rail_hand", "tile", "glass", "screen") else 0.9)
            for role, colour in COLOURS.items()}


# ---------------------------------------------------------------------------------------
m = start()
h = Build(NAME + "_hall")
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
def _wall_run(s, z0, z1, y0=0.0, y1=HALL_C):
    """A piece of the side wall on side s, z0..z1 in the right side's own z (the left is turned half round)."""
    a, b = sorted((s * z0, s * z1))
    h.box((s * (W + WALL / 2), (y0 + y1) / 2, (a + b) / 2), (WALL, y1 - y0, b - a), m["tile"], solid=True)


for s in (-1, 1):
    if TICKET:
        # the wall with two openings into the ticket hall: the gates' and the stair's door (the stair's own outer wall
        # stands in this one's place from the door on)
        _wall_run(s, -L, GATE_Z0)
        _wall_run(s, GATE_Z0, GATE_Z1, PLAT_H + DOOR_H + 0.4, HALL_C)
        _wall_run(s, GATE_Z0, GATE_Z1, 0.0, PLAT_H)
        _wall_run(s, GATE_Z1, DOOR_Z0)
        _wall_run(s, DOOR_Z0, DOOR_Z1, PLAT_H + DOOR_H, HALL_C)
        _wall_run(s, DOOR_Z0, DOOR_Z1, 0.0, PLAT_H)
        _wall_run(s, DOOR_Z1, L)
    else:
        h.box((s * (W + WALL / 2), HALL_C / 2, 0), (WALL, HALL_C, HALL_L), m["tile"], solid=True)
    h.box((s * (W - 0.02), 2.4, 0), (0.04, 0.35, HALL_L - 0.2), m["tile_band"])
for e in (-1, 1):
    z = e * (L + WALL / 2)
    for s in (-1, 1):
        x0, x1 = BOX_W / 2, W + WALL
        h.box((s * (x0 + x1) / 2, HALL_C / 2, z), (x1 - x0, HALL_C, WALL), m["tile"], solid=True)
    h.box((0, (BOX_C + HALL_C) / 2, z), (BOX_W, HALL_C - BOX_C, WALL), m["concrete_dark"], solid=True)
# the roof, open over each stair (x STAIR_X0 - WALL .. STAIR_X1 + WALL, z STAIR_Z0 - WALL .. STAIR_Z1, and the
# same turned half round on the left: item 235)
RX0, RX1 = STAIR_X0 - WALL, W + WALL
RZ0, RZ1 = STAIR_Z0 - WALL, STAIR_Z1
ry = HALL_C + ROOF / 2
h.box((0, ry, 0), (RX0 * 2, ROOF, HALL_L + WALL * 2), m["concrete_dark"], solid=True, faces={"bottom": m["ceiling"]})
for s in (-1, 1):
    a0, a1 = sorted((s * RZ0, -s * (L + WALL)))       # from the well's foot end to the hall's end behind it
    b0, b1 = sorted((s * RZ1, s * (L + WALL)))        # from the well's top end to the hall's end ahead
    for (z0, z1) in ((a0, a1), (b0, b1)):
        h.box((s * (RX0 + RX1) / 2, ry, (z0 + z1) / 2), (RX1 - RX0, ROOF, z1 - z0), m["concrete_dark"], solid=True, faces={"bottom": m["ceiling"]})
# (Item 269) beams across the ceiling every 4 m, so the roof overhead is not one flat sheet
z = -L + 2.0
while z < L:
    h.box((0, HALL_C - 0.12, z), (RX0 * 2, 0.24, 0.3), m["concrete"])
    z += 4.0
# light panels under the roof, over each platform
for s in (-1, 1):
    z = -FLAT + 2.0
    while z < FLAT:
        if not (RZ0 - 1.0 < s * z < RZ1 + 1.0):
            h.box((s * (EDGE + 2.0), HALL_C - 0.05, z), (0.5, 0.06, 2.4), m["light"])
        z += 4.0
# the boards, one on each side wall, a quarter of the way along (the board markers' places; the left one at
# +z, item 235, since its stair's well now stands at -z)
for s in (-1, 1):
    h.box((s * (W - 0.05), PLAT_H + 2.4, -s * HALL_L / 4), (0.06, 0.8, 2.2), m["board_frame"])
    h.box((s * (W - 0.09), PLAT_H + 2.4, -s * HALL_L / 4), (0.02, 0.6, 2.0), m["board"])
# benches against the side walls
for s in (-1, 1):
    for z in (-24.0, -6.0, 26.0) if s > 0 else (-26.0, 6.0, 24.0):        # (none on either stair's ground)
        h.box((s * (W - 0.35), PLAT_H + 0.45, z), (0.45, 0.06, 2.0), m["bench"], solid=True)
        for dz in (-0.8, 0.8):
            h.box((s * (W - 0.35), PLAT_H + 0.21, z + dz), (0.06, 0.42, 0.06), m["steel"])
# Item 352: the ticket halls, one beside each platform (the left turned half round)
if TICKET:
    def P(s, x, z):
        return (s * x, s * z)

    for s in (-1, 1):
        def tbox(c, size, mat, solid=False, faces=None):
            x, y, z = c
            h.box((s * x, y, s * z), size, mat, solid=solid, faces=faces)
        cx, cz = (TH_X0 + TH_X1) / 2, (TH_Z0 + TH_Z1) / 2
        dx, dz = TH_X1 - TH_X0, TH_Z1 - TH_Z0
        # its floor at the platform's level (with a passage, less the hole over the stair down to it)
        fx0, fx1, fz0, fz1 = TH_X0 - WALL, TH_X1 + WALL, TH_Z0 - WALL, TH_Z1 + WALL
        if PASSAGE:
            hx0 = PS_X0 - WALL
            floors = ((fx0, hx0, fz0, fz1), (hx0, fx1, fz0, 0.0), (hx0, fx1, PS_Z1, fz1), (TH_X1, fx1, 0.0, PS_Z1))
        else:
            floors = ((fx0, fx1, fz0, fz1),)
        for (x0, x1, z0, z1) in floors:
            tbox(((x0 + x1) / 2, PLAT_H / 2, (z0 + z1) / 2), (x1 - x0, PLAT_H, z1 - z0), m["concrete"], solid=True)
            tx0, tx1, tz0, tz1 = max(x0, TH_X0), min(x1, TH_X1), max(z0, TH_Z0), min(z1, TH_Z1)
            if tx1 - tx0 > 0.01 and tz1 - tz0 > 0.01:
                tbox(((tx0 + tx1) / 2, PLAT_H + 0.01, (tz0 + tz1) / 2), (tx1 - tx0, 0.02, tz1 - tz0), m["tile"])
        tbox((TH_X1 + WALL / 2, (PLAT_H + HALL_C) / 2, cz), (WALL, HALL_C - PLAT_H, dz + WALL * 2), m["tile"], solid=True)   # the far wall
        for zz in (TH_Z0 - WALL / 2, TH_Z1 + WALL / 2):
            tbox((cx, (PLAT_H + HALL_C) / 2, zz), (dx + WALL * 2, HALL_C - PLAT_H, WALL), m["tile"], solid=True)
        tbox((TH_X1 - 0.02, 2.9, cz), (0.04, 0.35, dz), m["tile_band"])
        rx0, rx1, rz0, rz1 = TH_X0 - WALL, TH_X1 + WALL, TH_Z0 - WALL, TH_Z1 + WALL
        if LIFT and s > 0:
            # the roof open over the lift's shaft (its walls' outside)
            ox0, ox1, oz0, oz1 = LX0 - LW, LX1 + LW, LZ0 - LW, LZ1 + LW
            pieces = ((rx0, ox0, rz0, rz1), (ox1, rx1, rz0, rz1), (ox0, ox1, rz0, oz0), (ox0, ox1, oz1, rz1))
        else:
            pieces = ((rx0, rx1, rz0, rz1),)
        for (x0, x1, z0, z1) in pieces:
            if x1 - x0 > 0.01 and z1 - z0 > 0.01:
                tbox(((x0 + x1) / 2, HALL_C + ROOF / 2, (z0 + z1) / 2), (x1 - x0, ROOF, z1 - z0), m["concrete_dark"], solid=True, faces={"bottom": m["ceiling"]})
        z = TH_Z0 + 2.0
        while z < TH_Z1 - 1.0:
            if not (LIFT and s > 0 and LZ0 - LW - 0.4 < z < LZ1 + LW + 0.4):
                tbox((cx, HALL_C - 0.05, z), (2.4, 0.06, 0.5), m["light"])
            z += 4.0
        # the fare gates across the opening: six cabinets, five lanes 1.0 m wide, a lit reader on each, glass paddles
        gx = W + WALL / 2
        n_lanes = 5
        cab = (GATE_Z1 - GATE_Z0 - n_lanes * 1.0) / (n_lanes + 1)
        for i in range(n_lanes + 1):
            gz = GATE_Z0 + cab / 2 + i * (cab + 1.0)
            tbox((gx, PLAT_H + 0.5, gz), (1.6, 1.0, cab), m["steel"], solid=True)
            tbox((gx - 0.5, PLAT_H + 1.01, gz), (0.3, 0.02, cab * 0.8), m["gate_lit"])
            if i < n_lanes:
                for side in (-1, 1):
                    tbox((gx, PLAT_H + 0.65, gz + cab / 2 + 0.5 + side * 0.27), (0.03, 0.6, 0.44), m["glass"])
        tbox((gx, PLAT_H + DOOR_H + 0.2, (GATE_Z0 + GATE_Z1) / 2), (WALL + 0.04, 0.4, GATE_Z1 - GATE_Z0), m["tile_band"])
        # the ticket machine wall: six machines on the far wall, a screen and a slot each
        # (with a passage the stair down takes the far wall from z 0 on, so the machines stand between it and the
        # kiosk, three of them, and three more on the stair's railing side facing the hall)
        spots = [(TH_X1, z, -1) for z in ((-3.4, -2.2, -1.0) if PASSAGE else tuple(i * 1.2 for i in range(6)))]
        if PASSAGE:
            spots += [(PS_X0 - WALL, z, -1) for z in (1.6, 2.8, 4.0)]
        for (wx, mz, f) in spots:
            tbox((wx - 0.3, PLAT_H + 0.9, mz), (0.6, 1.8, 1.0), m["machine"], solid=True)
            tbox((wx - 0.61, PLAT_H + 1.35, mz), (0.02, 0.45, 0.6), m["screen"])
            tbox((wx - 0.61, PLAT_H + 0.85, mz), (0.02, 0.08, 0.3), m["gate_lit"])
        if PASSAGE:
            tbox((TH_X1 - 0.05, PLAT_H + 2.3, -2.2), (0.06, 0.35, 3.6), m["roundel"])
        else:
            tbox((TH_X1 - 0.05, PLAT_H + 2.3, 3.0), (0.06, 0.35, 7.2), m["roundel"])
        # the map of the lines on the end wall by the street's middle: a white board, the Ditch line in its colour
        # across it and a second line crossing, the stations as dots
        mx, mzw = (TH_X0 + TH_X1) / 2, TH_Z0 + 0.04
        tbox((mx, PLAT_H + 1.8, mzw), (4.4, 2.2, 0.06), m["board_frame"])
        tbox((mx, PLAT_H + 1.8, mzw + 0.04), (4.2, 2.0, 0.02), m["map"])
        tbox((mx, PLAT_H + 1.8, mzw + 0.06), (3.8, 0.08, 0.02), m["roundel"])
        tbox((mx + 0.4, PLAT_H + 1.8, mzw + 0.07), (0.08, 1.6, 0.02), m["line_b"])
        for k in range(6):
            tbox((mx - 1.75 + k * 0.7, PLAT_H + 1.8, mzw + 0.08), (0.14, 0.14, 0.02), m["board"])
        # the kiosk in the corner by the end wall: a counter, a booth behind it, a lit band over it
        kx, kz = TH_X1 - 1.4, TH_Z0 + 1.6
        tbox((kx, PLAT_H + 0.55, kz), (2.6, 1.1, 0.6), m["kiosk"], solid=True)
        tbox((kx, PLAT_H + 1.12, kz), (2.7, 0.04, 0.7), m["bench"])
        tbox((kx, PLAT_H + 2.6, kz - 0.25), (2.7, 0.35, 0.08), m["light"])
        tbox((kx, PLAT_H + 1.6, kz - 1.2), (2.6, 1.0, 0.3), m["steel"])
        tbox((kx - 1.3, PLAT_H + 1.4, kz - 0.6), (0.06, 2.8, 1.2), m["kiosk"], solid=True)
        if PASSAGE:
            # the passage under the tracks, this side's half (x 0 .. the far wall; the other half is this one turned)
            pc = PF + PCL
            ow = PX + WALL
            tbox((ow / 2, PF - 0.15, 0.0), (ow, 0.3, PZ * 2 + WALL * 2), m["concrete"], solid=True)
            tbox((PX / 2, PF + 0.01, 0.0), (PX, 0.02, PZ * 2), m["tile"])
            tbox(((PX - 1.0) / 2, PF + 0.02, 0.0), (PX - 1.0, 0.02, 0.4), m["tile_band"])        # a line in the floor, the way across
            wx1 = PS_X0 - WALL                    # the +z wall stops where this side's stair comes in
            for (z, x1) in ((PZ + WALL / 2, wx1), (-(PZ + WALL / 2), ow)):
                tbox((x1 / 2, (PF + 0.0) / 2, z), (x1, -PF, WALL), m["tile"], solid=True)
                tbox((x1 / 2, PF + 1.6, z - 0.17 * (1 if z > 0 else -1)), (x1, 0.3, 0.04), m["tile_band"])
            tbox((PX + WALL / 2, PF / 2, 0.0), (WALL, -PF, PZ * 2 + WALL * 2), m["tile"], solid=True)        # the end wall
            for (x0, x1, z0, z1) in ((0.0, wx1, -PZ - WALL, PZ + WALL), (wx1, ow, -PZ - WALL, 0.0)):
                tbox(((x0 + x1) / 2, pc + 0.15, (z0 + z1) / 2), (x1 - x0, 0.3, z1 - z0), m["concrete_dark"], solid=True, faces={"bottom": m["ceiling"]})
            tbox(((wx1 + PX) / 2, (pc + 0.0) / 2, 0.0), (PX - wx1, -pc, 0.1), m["concrete_dark"])      # the face under the ticket hall's floor, over the stair's foot
            x = 2.0
            while x < wx1 - 1.0:
                tbox((x, pc - 0.05, 0.0), (2.0, 0.06, 0.5), m["light"])
                x += 4.0
            # the stair down from the ticket hall: steps drawn, one ramp solid, between the far wall and a wall on its inside
            sx, sw = (PS_X0 + PS_X1) / 2, PS_X1 - PS_X0
            n = int(round((PLAT_H - PF) / 0.16))
            rise, going = (PLAT_H - PF) / n, (PS_Z1 - PS_Z0) / n
            for i in range(n):
                z0 = PS_Z0 + i * going
                top = PF + (i + 1) * rise
                tbox((sx, (PF + top) / 2, z0 + going / 2), (sw, top - PF + 0.02, going), m["step"])
                tbox((sx, top + 0.005, z0 + 0.04), (sw, 0.01, 0.06), m["nosing"])
            pts = [(PS_X0, PS_Z0), (PS_X1, PS_Z0), (PS_X1, PS_Z1), (PS_X0, PS_Z1)]
            h.slab([(s * a, s * b) for (a, b) in pts], PF - 0.3, PLAT_H, m["step"], solid=True, seen=False,
                   top_y=[PF, PF, PLAT_H, PLAT_H])
            tbox((PS_X0 - WALL / 2, (PF + PLAT_H) / 2, (PS_Z0 + PS_Z1) / 2), (WALL, PLAT_H - PF, PS_Z1 - PS_Z0), m["tile"], solid=True)     # its inside wall
            tbox((TH_X1 + WALL / 2, PF / 2, (PS_Z1 - PZ - WALL) / 2), (WALL, -PF, PS_Z1 + PZ + WALL), m["tile"], solid=True)              # the far wall under the floor
            for xh in (PS_X0 + 0.08, PS_X1 - 0.08):
                a, b = (s * xh, PF + 0.9, s * PS_Z0), (s * xh, PLAT_H + 0.9, s * PS_Z1)
                h.beam(a, b, 0.05, 0.05, m["rail_hand"])
            # railings round the hole in the ticket hall's floor (its inside and its passage end; the top end is the way in)
            for (a, b) in (((PS_X0 - WALL / 2, 0.0), (PS_X0 - WALL / 2, PS_Z1)), ((PS_X0 - WALL, 0.0), (TH_X1, 0.0))):
                A, B = (s * a[0], s * a[1]), (s * b[0], s * b[1])
                h.beam((A[0], PLAT_H + 1.05, A[1]), (B[0], PLAT_H + 1.05, B[1]), 0.06, 0.06, m["rail_hand"])
                h.beam((A[0], PLAT_H + 0.6, A[1]), (B[0], PLAT_H + 0.6, B[1]), 0.03, 0.03, m["rail_hand"])
                d = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
                k = max(1, int(d / 1.4))
                for i in range(k + 1):
                    f = i / k
                    tbox((a[0] + (b[0] - a[0]) * f, PLAT_H + 0.55, a[1] + (b[1] - a[1]) * f), (0.06, 1.1, 0.06), m["rail_hand"])
                h.hit(((A[0] + B[0]) / 2, PLAT_H + 0.6, (A[1] + B[1]) / 2), (max(abs(B[0] - A[0]), 0.1), 1.2, max(abs(B[1] - A[1]), 0.1)))
            # over the stair's top, a lit band in the line's colour on the far wall: the way across
            tbox((TH_X1 - 0.05, PLAT_H + 2.6, (PS_Z0 + PS_Z1) / 2 + 2.0), (0.06, 0.4, 4.4), m["roundel"])
            tbox((TH_X1 - 0.09, PLAT_H + 2.6, (PS_Z0 + PS_Z1) / 2 + 2.0), (0.02, 0.12, 4.0), m["light"])
h.done(TITLE + "'s hall: 80 m long, 20.4 m wide, 5 m clear, two side platforms 6.88 m wide at 1 m, the edges 3.32 m "
       "from the middle, the roof open over a stair on each. Zero on the rail's floor in the middle; +z along the line. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 2.0, 0)))


# ---------------------------------------------------------------------------------------
m = start()
st = Build(NAME + "_stair")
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
    # the front wall leaves the foot of the stair open to the platform for its first 1.5 m; with a ticket hall
    # (item 352) the foot opens instead through the outer wall into it, and the front is closed
    za = STAIR_Z0 + (1.5 if x < SX and not TICKET else 0.0)
    if TICKET and x > SX:
        st.box((x, (lo + DROP - SURROUND) / 2, (DOOR_Z1 + STAIR_Z1) / 2), (WALL, DROP - SURROUND - lo, STAIR_Z1 - DOOR_Z1), m["tile"], solid=True)
        st.box((x, (PLAT_H + DOOR_H + DROP - SURROUND) / 2, (za + DOOR_Z1) / 2), (WALL, DROP - SURROUND - PLAT_H - DOOR_H, DOOR_Z1 - za), m["tile"], solid=True)
        continue
    st.box((x, (lo + DROP - SURROUND) / 2, (za + STAIR_Z1) / 2), (WALL, DROP - SURROUND - lo, STAIR_Z1 - za), m["tile"], solid=True)
ew0 = PLAT_H if TICKET else HALL_C      # the end wall over the stair's foot: down to the platform when the foot is closed
st.box((SX, (ew0 + DROP - SURROUND) / 2, STAIR_Z0 - WALL / 2), (SW + WALL * 2, DROP - SURROUND - ew0, WALL), m["tile"], solid=True)
# (Item 269: the front wall's first 1.5 m, left open to the platform, was open above the hall's roof too, a
# slot past the roof's edge to the land and the street over it.) Over the hall's roof it is closed.
st.box((STAIR_X0 - WALL / 2, (HALL_C + DROP - SURROUND) / 2, STAIR_Z0 + 0.75), (WALL, DROP - SURROUND - HALL_C, 1.5), m["tile"], solid=True)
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
st.done(TITLE + "'s way down: a stair at 1 in 2 from the right-hand platform (1 m) to the street (%.1f m), its well, "
        "and the surround at the street. Zero on the rail's floor in the hall's middle; +z along the line. "
        "Solid shape: 'solid-colonly'." % DROP,
        shots=(("front", 60, 25), ("back", 240, 25)), middle=bl((SX, DROP - 2.0, (STAIR_Z0 + STAIR_Z1) / 2)))


# ---------------------------------------------------------------------------------------
# Item 352: a glass canopy over one of the city station's stairs (the scene puts it over the right one only), in the
# stair's own space: four steel posts on the well's kerbs, a frame and a glass roof sloping to the street, over the
# stair's top half and the way in. Only the posts are solid.
if NAME == "station":
    m = start()
    cn = Build(NAME + "_canopy")
    cz0, cz1 = STAIR_Z1 - 7.0, STAIR_Z1 + 1.0
    cy0, cy1 = DROP + 3.4, DROP + 3.0
    for x in (WX0 - 0.1, WX1 + 0.1):
        for z in (cz0 + 0.3, cz1 - 0.3):
            cn.box((x, (DROP + (cy0 if z < cz0 + 1 else cy1)) / 2, z), (0.12, (cy0 if z < cz0 + 1 else cy1) - DROP, 0.12), m["steel"], solid=True)
        cn.beam((x, cy0, cz0), (x, cy1, cz1), 0.14, 0.18, m["steel"])
    for z, y in ((cz0, cy0), (cz1, cy1), ((cz0 + cz1) / 2, (cy0 + cy1) / 2)):
        cn.box((SX, y, z), (WX1 - WX0 + 0.6, 0.14, 0.12), m["steel"])
    cn.slab([(WX0 - 0.4, cz0 - 0.3), (WX1 + 0.4, cz0 - 0.3), (WX1 + 0.4, cz1 + 0.3), (WX0 - 0.4, cz1 + 0.3)], cy0 + 0.09, cy0 + 0.12,
            m["glass"], top_y=[cy0 + 0.12, cy0 + 0.12, cy1 + 0.12, cy1 + 0.12], bottom_y=[cy0 + 0.09, cy0 + 0.09, cy1 + 0.09, cy1 + 0.09])
    cn.done(TITLE + "'s glass canopy over a stair's top: four posts on the well's kerbs and a sloping glass roof. In the stair's "
            "space (zero on the rail's floor in the hall's middle). Solid shape: 'solid-colonly'.",
            shots=(("front", 60, 25), ("back", 240, 25)), middle=bl((SX, DROP + 2.0, (cz0 + cz1) / 2)))


# ---------------------------------------------------------------------------------------
# Item 352: the lift, from the right ticket hall's floor up to a glass box on the pavement (the city's station only).
#   station_lift       the shaft and the box, still: the shaft's walls in the ticket hall (tiled, a glass panel either
#                      side of the door, the door's opening on the -x face) and up through the land, the surround at
#                      the street (the hole round it plus 1.5 m, level with the land), and the glass box on it: steel
#                      posts, glass walls, a roof with a lit band and the line's colour, the door's opening on -x.
#   station_lift_car   the car, its zero on its floor's top in its middle: floor, glass walls on three sides (open on -x),
#                      roof with a light, a handrail. Seen only; core/blocks/lift.gd gives it its solid boxes.
#   station_lift_door  a landing door: a glass leaf in a steel frame, its zero at its foot's middle, 1.2 m wide across z.
#                      Seen only; lift.gd slides it and makes it solid while it is shut.
if LIFT:
    m = start()
    lf = Build(NAME + "_lift")
    cx, cz = (LX0 + LX1) / 2, (LZ0 + LZ1) / 2
    top = DROP + LBOX
    def side_walls(y0, y1, mat, solid=True, door=False):
        """The shaft's four walls between y0 and y1; with door, the -x one has the door's opening at y0."""
        for x in (LX1 + LW / 2,):
            lf.box((x, (y0 + y1) / 2, cz), (LW, y1 - y0, LZ1 - LZ0 + LW * 2), mat, solid=solid)
        for z in (LZ0 - LW / 2, LZ1 + LW / 2):
            lf.box((cx, (y0 + y1) / 2, z), (LX1 - LX0, y1 - y0, LW), mat, solid=solid)
        x = LX0 - LW / 2
        if door:
            lf.box((x, (y0 + y1) / 2, (LZ0 - LW + LD0) / 2), (LW, y1 - y0, LD0 - LZ0 + LW), mat, solid=solid)
            lf.box((x, (y0 + y1) / 2, (LD1 + LZ1 + LW) / 2), (LW, y1 - y0, LZ1 + LW - LD1), mat, solid=solid)
            if y1 - y0 > LDH + 0.01:
                lf.box((x, (y0 + LDH + y1) / 2, (LD0 + LD1) / 2), (LW, y1 - y0 - LDH, LD1 - LD0), mat, solid=solid)
        else:
            lf.box((x, (y0 + y1) / 2, cz), (LW, y1 - y0, LZ1 - LZ0 + LW * 2), mat, solid=solid)
    # in the ticket hall: tiled walls with the door, its frame lit in the line's colour, a call panel beside it
    side_walls(PLAT_H, HALL_C, m["tile"], door=True)
    lf.box((LX0 - LW - 0.02, PLAT_H + LDH + 0.12, (LD0 + LD1) / 2), (0.04, 0.24, LD1 - LD0 + 0.4), m["roundel"])
    for z in (LD0 - 0.08, LD1 + 0.08):
        lf.box((LX0 - LW - 0.02, PLAT_H + LDH / 2, z), (0.04, LDH, 0.1), m["steel"])
    lf.box((LX0 - LW - 0.03, PLAT_H + 1.1, LD0 - 0.45), (0.04, 0.3, 0.18), m["steel"])
    lf.box((LX0 - LW - 0.05, PLAT_H + 1.1, LD0 - 0.45), (0.02, 0.08, 0.08), m["gate_lit"])
    # through the ticket hall's roof and the land: plain concrete
    side_walls(HALL_C, DROP - SURROUND, m["concrete_dark"])
    # the surround at the street, the hole (the scene's LiftMouth, 3.6 by 3.8 m) plus 1.5 m round it, less the shaft;
    # its -x edge stops at the stair's surround (x 12.9)
    hx0, hx1 = max(cx - 1.8 - PAST, STAIR_X1 + MARGIN + PAST), cx + 1.8 + PAST
    hz0, hz1 = cz - 1.9 - PAST, cz + 1.9 + PAST
    sx0, sx1, sz0, sz1 = LX0 - LW, LX1 + LW, LZ0 - LW, LZ1 + LW
    ys = DROP - SURROUND / 2
    for (x0, x1, z0, z1) in ((hx0, sx0, hz0, hz1), (sx1, hx1, hz0, hz1), (sx0, sx1, hz0, sz0), (sx0, sx1, sz1, hz1)):
        lf.box(((x0 + x1) / 2, ys, (z0 + z1) / 2), (x1 - x0, SURROUND, z1 - z0), m["paving"], solid=True)
    # the shaft's top course, level with the street, and a sill at the door
    for (x0, x1, z0, z1) in ((sx0, LX0, sz0, LD0), (sx0, LX0, LD1, sz1), (LX1, sx1, sz0, sz1), (LX0, LX1, sz0, LZ0), (LX0, LX1, LZ1, sz1)):
        lf.box(((x0 + x1) / 2, ys, (z0 + z1) / 2), (x1 - x0, SURROUND, z1 - z0), m["concrete_dark"], solid=True)
    lf.box(((sx0 + LX0) / 2, ys, (LD0 + LD1) / 2), (LX0 - sx0, SURROUND, LD1 - LD0), m["steel"], solid=True)
    # the glass box: posts at the corners and either side of the door, glass walls, a roof with a lit band
    for x in (sx0 + 0.06, sx1 - 0.06):
        for z in (sz0 + 0.06, sz1 - 0.06):
            lf.box((x, (DROP + top) / 2, z), (0.12, LBOX, 0.12), m["steel"], solid=True)
    for z in (LD0 - 0.06, LD1 + 0.06):
        lf.box((sx0 + 0.06, (DROP + top) / 2, z), (0.12, LBOX, 0.12), m["steel"], solid=True)
    gy0, gy1 = DROP + 0.05, top - 0.05
    gm = (gy0 + gy1) / 2
    lf.box((sx1 - 0.06, gm, cz), (0.04, gy1 - gy0, sz1 - sz0 - 0.24), m["glass"], solid=True)
    for z in (sz0 + 0.06, sz1 - 0.06):
        lf.box((cx, gm, z), (sx1 - sx0 - 0.24, gy1 - gy0, 0.04), m["glass"], solid=True)
    x = sx0 + 0.06
    lf.box((x, gm, (sz0 + LD0) / 2), (0.04, gy1 - gy0, LD0 - sz0 - 0.24), m["glass"], solid=True)
    lf.box((x, gm, (LD1 + sz1) / 2), (0.04, gy1 - gy0, sz1 - LD1 - 0.24), m["glass"], solid=True)
    lf.box((x, (DROP + LDH + gy1) / 2, (LD0 + LD1) / 2), (0.04, gy1 - DROP - LDH, LD1 - LD0), m["glass"], solid=True)
    lf.box((cx, top + 0.1, cz), (sx1 - sx0 + 0.2, 0.2, sz1 - sz0 + 0.2), m["steel"], solid=True)
    lf.box((sx0 - 0.08, top - 0.25, cz), (0.04, 0.3, sz1 - sz0), m["light"])
    lf.box((sx0 - 0.11, top - 0.25, cz), (0.02, 0.18, 0.5), m["roundel"])
    lf.done(TITLE + "'s lift: the shaft from the right ticket hall's floor (1 m) up through the land to a glass box on the "
            "pavement (%.1f m), its door on the -x face at both ends. In the station's space. Solid shape: 'solid-colonly'." % DROP,
            shots=(("front", 250, 20), ("back", 60, 20)), middle=bl((cx, DROP, cz)))

    m = start()
    car = Build(NAME + "_lift_car")
    hw, hl = CAR_W / 2, CAR_L / 2
    car.box((0, -0.06, 0), (CAR_W, 0.12, CAR_L), m["steel"])
    car.box((0, 0.005, 0), (CAR_W - 0.1, 0.01, CAR_L - 0.1), m["floor"])
    for (x, z) in ((-hw + 0.04, -hl + 0.04), (-hw + 0.04, hl - 0.04), (hw - 0.04, -hl + 0.04), (hw - 0.04, hl - 0.04)):
        car.box((x, CAR_H / 2, z), (0.08, CAR_H, 0.08), m["steel"])
    car.box((hw - 0.03, CAR_H / 2, 0), (0.03, CAR_H - 0.1, CAR_L - 0.1), m["glass"])
    for z in (-hl + 0.03, hl - 0.03):
        car.box((0, CAR_H / 2, z), (CAR_W - 0.1, CAR_H - 0.1, 0.03), m["glass"])
    car.box((0, CAR_H - 0.04, 0), (CAR_W, 0.08, CAR_L), m["steel"])
    car.box((0, CAR_H - 0.09, 0), (1.2, 0.02, 0.6), m["light"])
    car.beam((hw - 0.1, 0.9, -hl + 0.3), (hw - 0.1, 0.9, hl - 0.3), 0.04, 0.04, m["steel"])
    car.box((-hw + 0.1, 1.1, -hl + 0.08), (0.12, 0.3, 0.04), m["machine"])
    car.box((-hw + 0.1, 1.15, -hl + 0.1), (0.06, 0.06, 0.01), m["gate_lit"])
    car.done(TITLE + "'s lift car: %.1f by %.1f m, %.1f m high, glass on three sides, open on -x. Its zero on its floor's top "
             "in its middle. Seen only (core/blocks/lift.gd makes it solid)." % (CAR_W, CAR_L, CAR_H),
             shots=(("front", 250, 20), ("back", 60, 20)), middle=bl((0, CAR_H / 2, 0)))

    m = start()
    dr = Build(NAME + "_lift_door")
    w = LD1 - LD0
    dr.box((0, LDH / 2, 0), (0.03, LDH - 0.08, w - 0.08), m["glass"])
    for z in (-w / 2 + 0.03, w / 2 - 0.03):
        dr.box((0, LDH / 2, z), (0.06, LDH, 0.06), m["steel"])
    for y in (0.03, LDH - 0.03):
        dr.box((0, y, 0), (0.06, 0.06, w), m["steel"])
    dr.box((0, 1.0, 0), (0.05, 0.04, w - 0.1), m["steel"])
    dr.done(TITLE + "'s lift landing door: a glass leaf %.1f m wide (across z) and %.1f m high, its zero at its foot's middle. "
            "Seen only (core/blocks/lift.gd slides it and makes it solid while shut)." % (w, LDH),
            shots=(("front", 90, 10), ("back", 270, 10)), middle=bl((0, LDH / 2, 0)))
