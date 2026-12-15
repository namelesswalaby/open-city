"""Stanehollow's pit, its top: the gate, the crusher and the lorry yard (Ada's design, DEVLOG
Windows 84, Part 2 "What is in it" and Part 3's table: "[74, 54] quarry_gate: gates, a weighbridge
and its hut, the fence, the start of the haul road", "[74, 53] quarry_crusher: the crusher, the
conveyor's head, the loading bank, the wagons", "[74, 55] quarry_yard: a lorry yard, corrugated
sheds"; Part 5, item 10; the PC's item 58).

Run with:  python art/build.py quarry_works
Writes these models to mods/base/models/ and their records to art/data/:

  quarry_fence      a 5 m piece of chain-link fence on steel posts, 2.2 m tall (solid). Zero at
                    its middle on the ground, its length along x.
  quarry_gates      the gateway: two concrete posts 11 m apart, two mesh leaves swung open back
                    along the fence, and a blank board on legs beside it (no lettering). Zero at
                    the middle of the gap, the gap along z (the road through it runs along x).
  weighbridge       a steel deck 3.4 x 16 m, 0.3 m up, with a ramp at each end (1 in 8) and low
                    kerbs. Zero at the middle of the deck on the ground, its length along x.
  weighbridge_hut   the weigh-clerk's hut: brick, 4 x 3 m, a big window onto the deck, the door
                    shut, a flat roof. Zero at the middle of its front face; the hut to the north.
  quarry_crusher    the crusher: a corrugated tower on four concrete legs (its box from 5 to 14 m),
                    a hopper on its roof, a chute down to 3.4 m over the wagons' track between the
                    legs, a stair to a gantry along its south face at 5 m (both solid), and the
                    conveyor's head: a truss falling east at 25 degrees from the hopper, 26 m out,
                    on a concrete trestle, its belt a walkable slope and its rail a grind. Zero on
                    the ground at the middle between the legs.
  loading_bank      a concrete bank 1.1 m high, 3 x 22 m, steps at its south end, and 60 m of the
                    wagons' track beside it (rails and sleepers, drawn only). Zero at the middle of
                    the track on the ground, the track along z; the bank to the west.
  stone_wagon       a tipping wagon for stone: a steel tub on a chassis and four wheels, 4.6 m
                    long. Zero on the ground at its middle, its length along z.
  quarry_shed       the lorry shed: corrugated, 24 x 14 m, 7 m to the eaves, open at its south end
                    (driven into), a shallow roof. Zero at the middle of its open end; the shed to
                    the north.
  quarry_workshop   the fitting shop: corrugated, 12 x 8 m, a roller door and a side door, both
                    shut. Zero at the middle of its front face; the shop to the north.
  quarry_lorry      a tipper lorry, parked: a cab and a steel body, 8.2 m. Zero on the ground at
                    its middle, its front to the south (+z). Solid as one box (a prop of the
                    block, not a car).
  haul_road         100 x 10 m of the haul road's chips, drawn only (the ground is the map's: F2).

The capitals below are what tools/make_quarry_works.py and tools/quarry_works.gd use.
The quarry company's colours and signs are the town's own: no real firm's name, colours,
mark or lettering.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a978f", "concrete_dark": "#6d6a64", "sheet": "#7f8a86", "sheet_rust": "#8a5a3c",
    "sheet_light": "#a9b1ab", "steel": "#4c5156", "steel_light": "#7b8186", "mesh": "#9aa0a2",
    "paint": "#c98f26", "paint_dark": "#3a3f2f", "brick": "#8a4b3a", "glass": "#1f2a30", "frame": "#e6e1d4",
    "door": "#3e4a3c", "rubber": "#1b1b1c", "belt": "#2a2826", "chips": "#8d887d", "timber": "#5a4532",
    "board": "#d9d4c6", "cab": "#b8602a", "stone": "#a7a49c", "iron": "#2f3133",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("glass", "steel_light") else 0.9)
            for role, colour in COLOURS.items()}


m = {}


def ribbed(b, along, at, a, c, y0, y1, material, rib, out=1, thick=0.12, solid=True, step=0.45):
    """A corrugated sheet wall: one box (solid) and ribs on its outer face (drawn only).
    along "x": it runs from x a to c at z = at; "z": from z a to c at x = at. `out` is the side
    (+1 or -1 on the other axis) the ribs stand on."""
    if along == "x":
        b.box(((a + c) / 2, (y0 + y1) / 2, at), (c - a, y1 - y0, thick), material, solid=solid)
    else:
        b.box((at, (y0 + y1) / 2, (a + c) / 2), (thick, y1 - y0, c - a), material, solid=solid)
    n = int((c - a) / step)
    for k in range(n):
        u = a + (k + 0.5) * (c - a) / n
        off = at + out * (thick / 2 + 0.03)
        if along == "x":
            b.box((u, (y0 + y1) / 2, off), (0.08, y1 - y0, 0.06), rib)
        else:
            b.box((off, (y0 + y1) / 2, u), (0.06, y1 - y0, 0.08), rib)


def mesh_panel(b, x0, x1, z, y0, y1, frame=None):
    """Chain link between x0 and x1 at z: wires on the diagonals, both ways, drawn only."""
    pitch = 0.32
    h = y1 - y0
    k = -int(h / pitch) - 1
    while x0 + k * pitch < x1:
        for sgn in (1, -1):
            xa = x0 + k * pitch
            pa, pb = (xa, y0), (xa + h, y1)
            if sgn < 0:
                pa, pb = (xa, y1), (xa + h, y0)
            (ua, va), (ub, vb) = pa, pb
            # clip the wire to [x0, x1]
            if ua < x0:
                va = va + (vb - va) * (x0 - ua) / (ub - ua)
                ua = x0
            if ub > x1:
                vb = va + (vb - va) * (x1 - ua) / (ub - ua)
                ub = x1
            if ub - ua > 0.05:
                b.beam((ua, va, z), (ub, vb, z), 0.02, 0.02, m["mesh"])
        k += 1
    for y in (y0 + 0.05, y1 - 0.03):
        b.beam((x0, y, z), (x1, y, z), 0.04, 0.04, frame or m["steel_light"])


# ---------------------------------------------------------------------------------------
# The fence: a 5 m piece.
FENCE_LEN, FENCE_H = 5.0, 2.2

m = start()
f = Build("quarry_fence")
for x in (-FENCE_LEN / 2, FENCE_LEN / 2):
    f.box((x, FENCE_H / 2 + 0.1, 0), (0.08, FENCE_H + 0.2, 0.08), m["steel"])
    f.box((x, 0.05, 0), (0.3, 0.1, 0.3), m["concrete"])
mesh_panel(f, -FENCE_LEN / 2, FENCE_LEN / 2, 0, 0.05, FENCE_H)
f.beam((-FENCE_LEN / 2, FENCE_H + 0.25, -0.12), (FENCE_LEN / 2, FENCE_H + 0.25, -0.12), 0.02, 0.02, m["steel"])  # a strand of wire on top
f.hit((0, FENCE_H / 2 + 0.1, 0), (FENCE_LEN, FENCE_H + 0.2, 0.1))
f.done("Stanehollow's quarry fence: a 5 m piece of chain link on steel posts, 2.2 m tall. Zero at its middle on the ground, along x. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 1.1, 0)))


# ---------------------------------------------------------------------------------------
# The gateway: posts 11 m apart along z, the leaves open back to the east along the fence line.
GATE_GAP = 11.0
GATE_LEAF = 5.2
GATE_H = 2.4
BOARD_AT = (-2.5, -8.5)                # the blank board's middle (x, z), outside the gap's north post

m = start()
g = Build("quarry_gates")
for s in (-1, 1):
    z = s * GATE_GAP / 2
    g.box((0, 1.5, z + s * 0.3), (0.6, 3.0, 0.6), m["concrete"], solid=True)
    g.box((0, 3.05, z + s * 0.3), (0.75, 0.12, 0.75), m["concrete_dark"])
    # the leaf, swung open through a quarter turn to lie along x, eastwards (into the works), at the post
    zl = z + s * 0.75
    g.box((GATE_LEAF / 2 + 0.3, GATE_H / 2 + 0.1, zl), (GATE_LEAF, 0.06, 0.06), m["paint"])
    for y in (0.2, GATE_H):
        g.beam((0.3, y, zl), (0.3 + GATE_LEAF, y, zl), 0.07, 0.07, m["paint"])
    for x in (0.3, 0.3 + GATE_LEAF):
        g.box((x, GATE_H / 2 + 0.1, zl), (0.07, GATE_H - 0.1, 0.07), m["paint"])
    g.beam((0.3, 0.2, zl), (0.3 + GATE_LEAF, GATE_H, zl), 0.06, 0.06, m["paint"])
    mesh_panel(g, 0.35, 0.25 + GATE_LEAF, zl, 0.25, GATE_H - 0.05, frame=m["paint"])
    g.hit((0.3 + GATE_LEAF / 2, GATE_H / 2 + 0.1, zl), (GATE_LEAF, GATE_H, 0.1))
bx, bz = BOARD_AT
for dz in (-1.1, 1.1):
    g.box((bx, 1.1, bz + dz), (0.1, 2.2, 0.1), m["steel"], solid=True)
g.box((bx, 2.0, bz), (0.08, 1.2, 2.6), m["board"], solid=True)
g.box((bx - 0.05, 2.45, bz), (0.02, 0.16, 2.4), m["paint"])            # a painted band: no words
g.box((bx - 0.05, 1.55, bz), (0.02, 0.1, 2.4), m["paint_dark"])
g.done("Stanehollow's quarry gateway: two concrete posts 11 m apart, two mesh leaves swung open along the fence, a blank board. "
       "Zero at the middle of the gap, the gap along z, the leaves to the east. Solid shape: 'solid-colonly'.",
       shots=(("front", 70, 14), ("back", 250, 14)), middle=bl((2, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The weighbridge.
WB_LEN, WB_W, WB_H = 16.0, 3.4, 0.3
WB_RAMP = 2.4                          # each ramp's length (1 in 8)

m = start()
w = Build("weighbridge")
w.box((0, WB_H / 2, 0), (WB_LEN, WB_H, WB_W), m["steel"], solid=True)
for k in range(9):                                                     # the deck's plates
    w.box((-WB_LEN / 2 + (k + 0.5) * WB_LEN / 9, WB_H + 0.005, 0), (WB_LEN / 9 - 0.06, 0.01, WB_W - 0.1), m["steel_light"])
for s in (-1, 1):
    x0 = s * WB_LEN / 2
    w.beam((x0, WB_H, 0), (x0 + s * WB_RAMP, 0.0, 0), WB_W, 0.08, m["concrete"], solid=True)
    w.box((0, WB_H + 0.1, s * (WB_W / 2 + 0.1)), (WB_LEN, 0.2, 0.2), m["paint"], solid=True)   # kerbs
w.box((0, 0.02, 0), (WB_LEN + 2 * WB_RAMP + 1.0, 0.04, WB_W + 1.2), m["concrete_dark"])
w.done("Stanehollow's weighbridge: a steel deck 3.4 x 16 m, 0.3 m up, a ramp at each end (1 in 8), low kerbs. Zero at the middle of the "
       "deck on the ground, along x. Solid shape: 'solid-colonly'.", shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((0, 0.3, 0)))


# ---------------------------------------------------------------------------------------
# The weigh-clerk's hut.
HUT_W, HUT_D, HUT_H = 4.0, 3.0, 2.8
HUT_WINDOW = (-0.6, 1.8)               # middle x, width (sill 1.0, head 2.1)
HUT_DOOR_X = 1.35

m = start()
h = Build("weighbridge_hut")
W, E, N, S = -HUT_W / 2, HUT_W / 2, -HUT_D, 0.0
T = 0.25
wx, ww = HUT_WINDOW
h.wall("x", S - T / 2, W, E, HUT_H, m["brick"], gaps=[(wx, ww, 1.0, 2.1), (HUT_DOOR_X, 0.9, 0.0, 2.05)], thick=T)
h.box((wx, 1.55, S - T / 2), (ww, 1.1, 0.05), m["glass"])
h.hit((wx, 1.55, S - T / 2), (ww, 1.1, 0.12))
h.box((wx, 0.95, S + 0.05), (ww + 0.2, 0.1, 0.2), m["concrete"])
h.box((HUT_DOOR_X, 1.025, S - T / 2), (0.9, 2.05, 0.08), m["door"], solid=True)
h.wall("x", N + T / 2, W, E, HUT_H, m["brick"], thick=T)
h.wall("z", W + T / 2, N + T, S - T, HUT_H, m["brick"], gaps=[(-1.5, 1.0, 1.0, 2.0)], thick=T)
h.box((W + T / 2, 1.5, -1.5), (0.05, 1.0, 1.0), m["glass"])
h.hit((W + T / 2, 1.5, -1.5), (0.12, 1.0, 1.0))
h.wall("z", E - T / 2, N + T, S - T, HUT_H, m["brick"], thick=T)
h.box((0, HUT_H + 0.1, -HUT_D / 2), (HUT_W + 0.5, 0.2, HUT_D + 0.5), m["concrete_dark"], solid=True)
h.box((0, HUT_H - 0.15, S + 0.1), (HUT_W + 0.3, 0.3, 0.06), m["paint"])          # the company's band, no words
h.box((0, 0.02, -HUT_D / 2), (HUT_W - 2 * T, 0.04, HUT_D - 2 * T), m["concrete"])
h.box((-1.0, 0.85, -1.0), (1.6, 0.06, 0.6), m["timber"])                         # the clerk's desk under the window
h.done("Stanehollow's weighbridge hut: brick, 4 x 3 m, a window onto the deck, the door shut, a flat roof. Zero at the middle of its "
       "front face; the hut to the north. Solid shape: 'solid-colonly'.", shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((0, 1.4, -1.5)))


# ---------------------------------------------------------------------------------------
# The crusher.
CR_SPAN = 8.0                          # the legs' middles are this far apart, both ways
CR_LEG = 0.9                           # each leg's side
CR_FLOOR = 5.0                         # the tower's floor (the ceiling over the track)
CR_TOP = 14.0                          # its eaves
CR_BOX = 9.0                           # the box's side (overhangs the legs)
CHUTE_LOW = 3.4                        # the chute's mouth over the track
JAW_SHAFT = (0.0, 4.3, 0.35)           # the jaw crusher's eccentric shaft (x, y, z): the swing jaw's pivot, the flywheels' axle
JAW_HALF = 0.7                         # half the jaws' width; the flywheels turn at x = +-(JAW_HALF + 0.5)
HOPPER_Y = CR_TOP + 2.2               # the hopper's rim
GANTRY = (CR_FLOOR, 2.0)               # the gantry along the south face: its floor, its width
STAIR = (-4.5 - 9.0, -4.5)             # the stair: from x, to x, along the gantry's line (south of the box)
HEAD_X0, HEAD_Y0 = CR_BOX / 2 - 0.5, CR_TOP + 1.6     # where the belt leaves the hopper
HEAD_RUN = 26.0                        # how far east the conveyor's head goes (to the square's edge and over)
HEAD_PITCH = math.radians(25.0)
TRESTLE_X = 18.0                       # its concrete trestle

m = start()
c = Build("quarry_crusher")
half = CR_SPAN / 2
for x in (-half, half):
    for z in (-half, half):
        c.box((x, CR_FLOOR / 2, z), (CR_LEG, CR_FLOOR, CR_LEG), m["concrete"], solid=True)
        c.box((x, 0.1, z), (CR_LEG + 0.4, 0.2, CR_LEG + 0.4), m["concrete_dark"])
for x in (-half, half):                                                           # beams on the legs
    c.box((x, CR_FLOOR - 0.35, 0), (CR_LEG, 0.7, CR_SPAN), m["concrete"], solid=True)
B = CR_BOX / 2
c.box((0, CR_FLOOR + 0.15, 0), (CR_BOX, 0.3, CR_BOX), m["concrete_dark"], solid=True)       # the floor (the ceiling under)
ribbed(c, "x", B, -B, B, CR_FLOOR + 0.3, CR_TOP, m["sheet"], m["sheet_light"], out=1)
ribbed(c, "x", -B, -B, B, CR_FLOOR + 0.3, CR_TOP, m["sheet"], m["sheet_light"], out=-1)
ribbed(c, "z", B, -B, B, CR_FLOOR + 0.3, CR_TOP, m["sheet"], m["sheet_light"], out=1)
ribbed(c, "z", -B, -B, B, CR_FLOOR + 0.3, CR_TOP, m["sheet"], m["sheet_light"], out=-1)
for z in (-2.0, 1.5):                                                             # rust runs down the sheets
    c.box((-B - 0.1, CR_TOP - 3.0, z), (0.04, 5.5, 0.9), m["sheet_rust"])
c.box((B + 0.1, CR_TOP - 2.5, -1.0), (0.04, 4.0, 1.2), m["sheet_rust"])
c.box((0, CR_FLOOR + 3.5, B + 0.12), (CR_BOX - 0.8, 0.5, 0.04), m["paint"])       # the company's band on the south face
c.box((-2.5, CR_FLOOR + 1.1, B + 0.08), (1.0, 2.1, 0.06), m["door"])              # the door off the gantry (shut, drawn)
c.box((0, CR_TOP + 0.15, 0), (CR_BOX + 0.6, 0.3, CR_BOX + 0.6), m["steel"], solid=True)    # the roof
# the hopper on the roof: an upturned pyramid of sheets on a frame
for s in (-1, 1):
    c.beam((s * 1.0, CR_TOP + 0.3, -1.0), (s * 2.4, HOPPER_Y, -2.4), 0.1, 0.1, m["steel"])
    c.beam((s * 1.0, CR_TOP + 0.3, 1.0), (s * 2.4, HOPPER_Y, 2.4), 0.1, 0.1, m["steel"])
c.slab([(-2.4, -2.4), (2.4, -2.4), (2.4, 2.4), (-2.4, 2.4)], HOPPER_Y - 0.15, HOPPER_Y, m["steel_light"])
for s in (-1, 1):
    c.beam((0, CR_TOP + 0.3, s * 1.0), (0, HOPPER_Y, s * 2.4), 2.0 + 2.8, 0.06, m["sheet_rust"], solid=True)
    c.beam((s * 1.0, CR_TOP + 0.3, 0), (s * 2.4, HOPPER_Y, 0), 0.06, 2.0 + 2.8, m["sheet_rust"], solid=True)
# the jaw crusher, hung open under the floor between the legs (the PC's item 73): a feed chute down
# from the floor, two cheek plates, the fixed jaw, bearings for the eccentric shaft, and the mouth
# over the wagons. The swing jaw and the two flywheels move: art/quarry_machines.py's crusher_jaw
# and crusher_flywheel, stood at JAW_SHAFT by tools/make_quarry_works.py (quarry_jaw, quarry_flywheel).
c.box((0, CR_FLOOR - 0.2, -0.1), (1.4, 0.4, 1.4), m["sheet_rust"], solid=True)            # the feed chute out of the floor
for s in (-1, 1):
    c.box((s * (JAW_HALF + 0.06), (JAW_SHAFT[1] + CHUTE_LOW) / 2 + 0.05, -0.15), (0.12, JAW_SHAFT[1] - CHUTE_LOW + 0.5, 1.6),
          m["steel"], solid=True)                                                         # the cheek plates
    c.box((s * (JAW_HALF + 0.2), JAW_SHAFT[1], JAW_SHAFT[2]), (0.28, 0.36, 0.5), m["iron"])     # the shaft's bearings
    c.box((s * (JAW_HALF + 0.06), JAW_SHAFT[1] - 0.45, -0.95), (0.2, 0.2, 0.2), m["paint"])     # the frame's corner, painted
c.box((0, JAW_SHAFT[1], JAW_SHAFT[2]), (2 * JAW_HALF + 1.3, 0.12, 0.12), m["steel_light"])     # the eccentric shaft, end to end
c.box((0, (JAW_SHAFT[1] + CHUTE_LOW) / 2, -0.85), (2 * JAW_HALF, JAW_SHAFT[1] - CHUTE_LOW, 0.25), m["steel"], solid=True)  # the fixed jaw
for k in range(6):                                                                           # its ribs, facing the swing jaw
    x = -JAW_HALF + (k + 0.5) * 2 * JAW_HALF / 6
    c.box((x, (JAW_SHAFT[1] + CHUTE_LOW) / 2, -0.7), (0.1, JAW_SHAFT[1] - CHUTE_LOW - 0.1, 0.08), m["sheet_rust"])
c.box((0, JAW_SHAFT[1] - 0.95, 0.75), (2 * JAW_HALF, 0.3, 0.3), m["iron"])                  # the toggle's seat behind the swing jaw
c.box((0, CHUTE_LOW - 0.1, -0.4), (1.6, 0.2, 1.4), m["steel"])                             # the mouth's lip over the wagons
# the stair (a solid slope, its treads drawn) up the south side to the gantry
sx0, sx1 = STAIR
gz = B + GANTRY[1] / 2 + 0.1
lift = 0.06 / math.cos(math.atan2(CR_FLOOR, sx1 - sx0))                      # the slope's top meets the ground and the gantry flush
c.beam((sx0, -lift, gz), (sx1, CR_FLOOR - lift, gz), 1.2, 0.12, m["steel"], solid=True)
steps = 24
for k in range(steps):
    x = sx0 + (k + 0.5) * (sx1 - sx0) / steps
    y = (k + 0.5) * CR_FLOOR / steps
    c.box((x, y + 0.08, gz), (0.3, 0.04, 1.2), m["steel_light"])
for side in (-1, 1):
    c.beam((sx0, 1.0, gz + side * 0.62), (sx1, CR_FLOOR + 1.0, gz + side * 0.62), 0.05, 0.05, m["paint"])
# the gantry along the south face, from the stair's head to the east leg
c.box(((sx1 + B) / 2 - 0.0, CR_FLOOR - 0.05, gz), (B - sx1 + 0.0, 0.1, GANTRY[1]), m["steel"], solid=True)
c.box(((sx1 + B) / 2, CR_FLOOR + 1.0, gz + GANTRY[1] / 2), (B - sx1, 0.05, 0.05), m["paint"])
c.hit(((sx1 + B) / 2, CR_FLOOR + 0.55, gz + GANTRY[1] / 2), (B - sx1, 1.1, 0.06))           # its rail stops a fall
c.hit((B + 0.1, CR_FLOOR + 0.55, gz), (0.06, 1.1, GANTRY[1]))
for x in range(int(sx1), int(B) + 1, 2):
    c.box((x, CR_FLOOR + 0.5, gz + GANTRY[1] / 2), (0.05, 1.0, 0.05), m["paint"])
    c.beam((x, CR_FLOOR - 0.1, gz + GANTRY[1] / 2), (x, 0.0, gz + GANTRY[1] / 2 + 1.0), 0.08, 0.08, m["steel"])
# the conveyor's head: from the hopper, east and down
dx = HEAD_RUN
dy = dx * math.tan(HEAD_PITCH)
a = (HEAD_X0, HEAD_Y0, 0.0)
bb = (HEAD_X0 + dx, HEAD_Y0 - dy, 0.0)
c.beam(a, bb, 1.2, 0.12, m["belt"], solid=True)                                   # the belt: walkable
for side in (-1, 1):
    za = side * 0.9
    c.beam((a[0], a[1] - 0.6, za), (bb[0], bb[1] - 0.6, za), 0.1, 0.25, m["paint"])       # the truss's chords
    c.beam((a[0], a[1] + 0.9, za), (bb[0], bb[1] + 0.9, za), 0.06, 0.06, m["steel_light"])  # the rail (a grind)
    n = 13
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        p0 = (a[0] + dx * t0, a[1] - dy * t0 - 0.6, za)
        p1 = (a[0] + dx * t1, a[1] - dy * t1 + 0.9, za)
        c.beam(p0, p1, 0.06, 0.06, m["paint"])
        c.box((a[0] + dx * t0, a[1] - dy * t0 + 0.15, za), (0.06, 1.5, 0.06), m["paint"])
tx = HEAD_X0 + (TRESTLE_X - HEAD_X0)
ty = HEAD_Y0 - (TRESTLE_X - HEAD_X0) * math.tan(HEAD_PITCH) - 0.7
for z in (-1.0, 1.0):
    c.box((TRESTLE_X, ty / 2, z), (0.6, ty, 0.6), m["concrete"], solid=True)
c.box((TRESTLE_X, ty, 0), (0.8, 0.5, 2.6), m["concrete"], solid=True)
c.box((HEAD_X0 + 0.6, HEAD_Y0 + 0.4, 0), (1.6, 1.6, 2.4), m["steel"], solid=True)   # the head drum's housing
c.done("Stanehollow's crusher: a corrugated tower on four concrete legs (5 to 14 m), a hopper on its roof, a jaw crusher's frame hung open between the legs (its jaw and flywheels are art/quarry_machines.py's), "
       "a stair to a gantry along its south face, and the conveyor's head falling east at 25 degrees on a trestle. Zero on the ground "
       "between the legs. Solid shape: 'solid-colonly'.", shots=(("front", 35, 15), ("back", 215, 15)), middle=bl((6, 8, 0)))


# ---------------------------------------------------------------------------------------
# The loading bank and the wagons' track.
BANK = (-3.2, 3.0, 22.0, 1.1)          # middle x, width, length, height (its middle z is BANK_Z)
BANK_Z = -18.0
TRACK_LEN = 60.0
GAUGE = 1.435

m = start()
lb = Build("loading_bank")
bx, bw, bln, bh = BANK
lb.box((bx, bh / 2, BANK_Z), (bw, bh, bln), m["concrete"], solid=True)
lb.box((bx + bw / 2 - 0.1, bh + 0.02, BANK_Z), (0.2, 0.04, bln), m["paint"])           # its edge painted
for k in range(4):                                                                     # steps at its south end, each from the ground
    # (Windows 343: each was centred at (k + 0.5) / 4 of the bank's height but (k + 1) / 4 tall, so the top one stood
    # 1.51 m on a 1.1 m bank, 0.41 m off the ground, and 0.18 m short of the bank's end; landsolid found it)
    lb.box((bx, (k + 1) * bh / 8, BANK_Z + bln / 2 + 0.175 + (3 - k) * 0.35), (bw - 0.4, bh / 4 * (k + 1), 0.35), m["concrete_dark"], solid=True)
for s in (-1, 1):
    lb.box((s * GAUGE / 2, 0.12, 0), (0.08, 0.12, TRACK_LEN), m["steel_light"])
for k in range(int(TRACK_LEN / 0.8)):
    lb.box((0, 0.05, -TRACK_LEN / 2 + 0.4 + k * 0.8), (2.4, 0.1, 0.24), m["timber"])
lb.box((0, 0.015, 0), (3.2, 0.03, TRACK_LEN), m["chips"])
lb.box((0, 0.6, -TRACK_LEN / 2 + 0.3), (2.4, 1.2, 0.3), m["paint"], solid=True)       # a buffer at the track's north end
lb.done("Stanehollow's loading bank: concrete, 1.1 m high, 3 x 22 m, steps at its south end, beside 60 m of the wagons' track. Zero at "
        "the middle of the track on the ground, the track along z, the bank to the west. Solid shape: 'solid-colonly'.",
        shots=(("front", 60, 20), ("back", 240, 20)), middle=bl((-2, 0.5, -10)))


# ---------------------------------------------------------------------------------------
# A stone wagon.
WAGON_LEN, WAGON_W, WAGON_H = 4.6, 2.3, 2.1

m = start()
wg = Build("stone_wagon")
wg.box((0, 0.75, 0), (1.6, 0.25, WAGON_LEN), m["steel"], solid=True)
for z in (-1.4, 1.4):
    for x in (-GAUGE / 2, GAUGE / 2):
        wg.box((x, 0.38, z), (0.12, 0.72, 0.72), m["steel"])                          # a wheel
        wg.box((x, 0.38, z), (0.13, 0.5, 0.5), m["steel_light"])
    wg.box((0, 0.5, z), (GAUGE + 0.3, 0.12, 0.12), m["steel"])
wg.slab([(-WAGON_W / 2, -WAGON_LEN / 2 + 0.2), (WAGON_W / 2, -WAGON_LEN / 2 + 0.2), (WAGON_W / 2, WAGON_LEN / 2 - 0.2), (-WAGON_W / 2, WAGON_LEN / 2 - 0.2)],
        0.9, WAGON_H, m["paint_dark"], solid=True)
wg.box((0, WAGON_H + 0.02, 0), (WAGON_W - 0.3, 0.04, WAGON_LEN - 0.7), m["stone"])     # a load of stone
for z in (-WAGON_LEN / 2 - 0.05, WAGON_LEN / 2 + 0.05):
    wg.box((0, 0.8, z), (0.5, 0.25, 0.3), m["steel_light"])                             # couplings
for k in range(5):
    wg.box((-WAGON_W / 2 - 0.03, 1.5, -1.6 + k * 0.8), (0.04, 1.1, 0.08), m["steel"])
    wg.box((WAGON_W / 2 + 0.03, 1.5, -1.6 + k * 0.8), (0.04, 1.1, 0.08), m["steel"])
wg.done("Stanehollow's stone wagon: a steel tub on a chassis and four wheels, 4.6 m long. Zero on the ground at its middle, along z. "
        "Solid shape: 'solid-colonly'.", shots=(("front", 60, 15), ("back", 240, 15)), middle=bl((0, 1.1, 0)))


# ---------------------------------------------------------------------------------------
# The lorry shed: open at its south end.
SHED_W, SHED_D, SHED_EAVES, SHED_RISE = 14.0, 24.0, 7.0, 1.6

m = start()
s = Build("quarry_shed")
W, E, N, S = -SHED_W / 2, SHED_W / 2, -SHED_D, 0.0
ribbed(s, "x", N + 0.06, W, E, 0.0, SHED_EAVES, m["sheet"], m["sheet_light"], out=-1)
ribbed(s, "z", W + 0.06, N, S, 0.0, SHED_EAVES, m["sheet"], m["sheet_light"], out=-1)
ribbed(s, "z", E - 0.06, N, S, 0.0, SHED_EAVES, m["sheet"], m["sheet_light"], out=1)
for z in (S - 0.2, -8.0, -16.0):                                                     # its frames
    for x in (W + 0.25, E - 0.25):
        s.box((x, SHED_EAVES / 2, z), (0.3, SHED_EAVES, 0.3), m["steel"], solid=True)
    s.box((0, SHED_EAVES - 0.25, z), (SHED_W, 0.4, 0.25), m["steel"])
s.box((0, SHED_EAVES + SHED_RISE / 2 + 0.3, S - 0.1), (SHED_W, SHED_RISE + 0.6, 0.12), m["sheet"])    # the gable over the opening
s.gable((0, SHED_EAVES, -SHED_D / 2), (SHED_W + 0.6, SHED_D + 0.6), SHED_RISE, m["sheet_rust"], ridge="z")
s.box((W + 0.1, 2.0, -10.0), (0.04, 3.0, 2.0), m["sheet_rust"])
s.box((0, 0.02, -SHED_D / 2), (SHED_W - 0.3, 0.04, SHED_D - 0.2), m["concrete_dark"])
s.box((-4.5, 0.6, N + 1.0), (3.0, 1.2, 1.2), m["steel_light"], solid=True)           # a bench of tools at the back
s.done("Stanehollow's lorry shed: corrugated, 14 x 24 m, 7 m to the eaves, open at its south end. Zero at the middle of the opening; "
       "the shed to the north. Solid shape: 'solid-colonly'.", shots=(("front", 25, 12), ("back", 205, 12)), middle=bl((0, 3.5, -12)))


# ---------------------------------------------------------------------------------------
# The fitting shop.
WS_W, WS_D, WS_EAVES = 12.0, 8.0, 4.5
WS_ROLLER = (-2.0, 4.0, 3.6)           # the roller door: middle x, width, height

m = start()
k = Build("quarry_workshop")
W, E, N, S = -WS_W / 2, WS_W / 2, -WS_D, 0.0
rx, rw, rh = WS_ROLLER
ribbed(k, "x", S - 0.06, W, rx - rw / 2, 0.0, WS_EAVES, m["sheet"], m["sheet_light"], out=1)
ribbed(k, "x", S - 0.06, rx + rw / 2, E, 0.0, WS_EAVES, m["sheet"], m["sheet_light"], out=1)
ribbed(k, "x", S - 0.06, rx - rw / 2, rx + rw / 2, rh, WS_EAVES, m["sheet"], m["sheet_light"], out=1)
k.box((rx, rh / 2, S - 0.1), (rw, rh, 0.1), m["steel_light"], solid=True)             # the roller door, down
for j in range(int(rh / 0.25)):
    k.box((rx, 0.12 + j * 0.25, S - 0.04), (rw, 0.03, 0.02), m["steel"])
k.box((3.5, 1.05, S + 0.02), (0.9, 2.1, 0.06), m["door"], solid=True)                 # the side door, shut
ribbed(k, "x", N + 0.06, W, E, 0.0, WS_EAVES, m["sheet"], m["sheet_light"], out=-1)
ribbed(k, "z", W + 0.06, N, S, 0.0, WS_EAVES, m["sheet"], m["sheet_light"], out=-1)
ribbed(k, "z", E - 0.06, N, S, 0.0, WS_EAVES, m["sheet"], m["sheet_light"], out=1)
k.gable((0, WS_EAVES, -WS_D / 2), (WS_W + 0.5, WS_D + 0.5), 1.2, m["sheet_rust"], ridge="x", ends=m["sheet"])
k.box((0, WS_EAVES - 0.3, S + 0.1), (WS_W, 0.3, 0.05), m["paint"])
k.done("Stanehollow's fitting shop: corrugated, 12 x 8 m, a roller door and a side door, both shut. Zero at the middle of its front face; "
       "the shop to the north. Solid shape: 'solid-colonly'.", shots=(("front", 25, 10), ("back", 205, 10)), middle=bl((0, 2.5, -4)))


# ---------------------------------------------------------------------------------------
# A tipper lorry, parked.
LORRY_LEN, LORRY_W = 8.2, 2.5

m = start()
l = Build("quarry_lorry")
L2 = LORRY_LEN / 2
l.box((0, 0.95, 0), (1.0, 0.3, LORRY_LEN - 0.4), m["steel"])                           # the chassis
for z in (L2 - 1.3, -L2 + 2.6, -L2 + 1.2):
    for x in (-1.0, 1.0):
        l.box((x, 0.55, z), (0.45, 1.1, 1.1), m["rubber"])
        l.box((x * 1.03, 0.55, z), (0.42, 0.45, 0.45), m["steel_light"])
l.box((0, 1.85, L2 - 1.1), (LORRY_W, 1.9, 2.0), m["cab"])                              # the cab
l.box((0, 2.2, L2 - 0.08), (LORRY_W - 0.3, 0.8, 0.04), m["glass"])
for x in (-LORRY_W / 2 - 0.01, LORRY_W / 2 + 0.01):
    l.box((x, 2.25, L2 - 0.9), (0.03, 0.6, 1.0), m["glass"])
l.box((0, 0.95, L2 + 0.05), (LORRY_W - 0.2, 0.35, 0.15), m["steel"])
for x in (-0.95, 0.95):
    l.box((x, 1.25, L2 + 0.02), (0.3, 0.15, 0.04), m["frame"])                         # the lamps
l.slab([(-LORRY_W / 2, -L2), (LORRY_W / 2, -L2), (LORRY_W / 2, L2 - 2.3), (-LORRY_W / 2, L2 - 2.3)], 1.15, 2.7, m["paint"])
l.box((0, 2.72, -L2 + (LORRY_LEN - 2.3) / 2), (LORRY_W - 0.3, 0.04, LORRY_LEN - 2.6), m["chips"])
l.hit((0, 1.45, 0), (LORRY_W, 2.9, LORRY_LEN))
l.done("Stanehollow's tipper lorry, parked: a cab and a steel body, 8.2 m. Zero on the ground at its middle, its front to the south (+z). "
       "Solid as one box. Solid shape: 'solid-colonly'.", shots=(("front", 35, 12), ("back", 215, 12)), middle=bl((0, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The haul road's chips: drawn only.
ROAD_LEN, ROAD_W = 100.0, 10.0

m = start()
r = Build("haul_road", solid_name=None)
r.box((0, 0.025, 0), (ROAD_LEN, 0.03, ROAD_W), m["chips"])
for k in range(10):                                                                     # wheel ruts
    for z in (-3.2, -1.4, 1.4, 3.2):
        r.box((-ROAD_LEN / 2 + (k + 0.5) * ROAD_LEN / 10, 0.045, z), (ROAD_LEN / 10 - 0.3, 0.01, 0.6), m["concrete_dark"])
r.done("Stanehollow's haul road: 100 x 10 m of grey chips with ruts, drawn only. Zero at its middle, along x.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 0, 0)))
