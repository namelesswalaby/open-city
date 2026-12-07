"""Stanehollow's pit, inside the rim: the bench, the crane, the slip and the Leap (Ada's design,
DEVLOG Windows 84, Part 2 "What is in it" and Part 3's table: "[75, 53] quarry_bench: the
conveyor's foot, rock stacks, the magazine, a wrecked drill rig", "[77, 53] quarry_crane: the
derrick on the north rim, cut blocks", "[76, 55] quarry_slip: the pump house, the slip, the
drowned lorry, the boat", "[78, 56] quarry_leap: the fence's gap, a ledge, signs"; Part 5,
item 11; the PC's item 59). The fence piece and the lorry are art/quarry_works.py's.

Run with:  python art/build.py quarry_pit
Writes these models to mods/base/models/ and their records to art/data/:

  conveyor_foot     the conveyor's lower length: a truss from its tail on the top bench up to the
                    crusher's head (FOOT_RUN along, FOOT_RISE up), its belt a walkable slope and its
                    rails drawn for the grind; the tail drum's frame and a feed hopper at the foot, a
                    transfer tower where it meets the head. Zero on the ground under the tail, the
                    truss rising along +x.
  drift_headwall    the Drift's headwall, bricked up: a stone wall 12 m wide and 9 m high with a
                    round arch filled with brick, wing walls and a coping. Zero on the bench in front
                    of it; the wall's face at x = -HEADWALL_BACK, looking along +x.
  quarry_magazine   the powder magazine: a stone hut 3 m square, its iron door swung open (walked
                    into), a concrete roof. Zero on the ground at its middle; the door in the +z face.
  drill_rig         a wrecked drill rig: a tracked base and cab, rusted, its mast fallen beside it.
                    Zero on the ground at the base's middle, its length along x.
  cut_stack         cut blocks 2 x 1 x 1 m, stacked in steps (three, two, one): cover and a way up.
                    Zero on the ground at the stack's middle, the steps rising along +x.
  derrick           a derrick crane: a lattice mast of 18 m held by two stiff legs, a jib of 22 m
                    raised 30 degrees out along +z, a block hanging from it, a winch house. Zero on
                    the ground at the mast's foot.
  pump_house        the pump house: brick, 6 x 4 m, a slate roof, its door shut; its pipe runs out
                    of the +z face and down into the water. Zero on the ground at its middle.
  quarry_slip       the slip: a concrete slab 8 m wide falling 1 in 10 for 55 m along +z, kerbs,
                    drawn only (the ground is the map's ramp, F2). Zero at its top.
  quarry_sign       a warning sign on a post: a yellow triangle with a figure falling, no words.
                    Zero on the ground at the post, the board facing +z.
  leap_lip          the Leap's ledge: a broken concrete slab 10 m along the edge, its outer 4 m out
                    over the face. Zero on the ground at its back edge's middle line; the pit at -x.

The capitals below are what tools/make_quarry_pit.py and tools/quarry_pit.gd use. The company's
colours are the town's own (art/quarry_works.py): no real firm's name, colours, mark or lettering.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a978f", "concrete_dark": "#6d6a64", "steel": "#4c5156", "steel_light": "#7b8186",
    "paint": "#c98f26", "paint_dark": "#3a3f2f", "rust": "#8a5a3c", "rust_dark": "#5e3b28", "belt": "#2a2826",
    "stone": "#a7a49c", "stone_dark": "#7f7c74", "brick": "#8a4b3a", "iron": "#2f3133", "slate": "#3b4046",
    "rubber": "#1b1b1c", "glass": "#1f2a30", "sign": "#e2b320", "sign_ink": "#151515", "sign_edge": "#b5261e",
    "rope": "#5b5246", "timber": "#5a4532", "dark": "#0d0d0e",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("glass", "steel_light") else 0.9)
            for role, colour in COLOURS.items()}


def truss(b, a, c, half, m, chord, rail_up=0.9, n=10, solid_belt=True):
    """A conveyor truss from a to c (game points on the belt's line, both at z = 0): the belt (a
    solid slope you walk), two chords under it, rails a person grinds, diagonals."""
    b.beam(a, c, 1.2, 0.12, m["belt"])
    if solid_belt:                      # the belt's solid: tilted slabs a few metres long, each 0.4 m deep (a beam's solid did not
        k_n = 8                         # reach the imported shape here, Windows 93), its top the belt's top
        lift = 0.06 / math.cos(math.atan2(c[1] - a[1], c[0] - a[0]))
        for k in range(k_n):
            x0, x1 = a[0] + (c[0] - a[0]) * k / k_n, a[0] + (c[0] - a[0]) * (k + 1) / k_n
            y0, y1 = a[1] + (c[1] - a[1]) * k / k_n + lift, a[1] + (c[1] - a[1]) * (k + 1) / k_n + lift
            b.slab([(x0, -0.6), (x1, -0.6), (x1, 0.6), (x0, 0.6)], min(y0, y1) - 0.4, max(y0, y1), m["belt"], solid=True, seen=False,
                   top_y=[y0, y1, y1, y0])
    for side in (-1, 1):
        za = side * half
        b.beam((a[0], a[1] - 0.6, za), (c[0], c[1] - 0.6, za), 0.1, 0.25, chord)
        b.beam((a[0], a[1] + rail_up, za), (c[0], c[1] + rail_up, za), 0.06, 0.06, m["steel_light"])
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p0 = (a[0] + (c[0] - a[0]) * t0, a[1] + (c[1] - a[1]) * t0 - 0.6, za)
            p1 = (a[0] + (c[0] - a[0]) * t1, a[1] + (c[1] - a[1]) * t1 + rail_up, za)
            b.beam(p0, p1, 0.06, 0.06, chord)
            b.box((p0[0], p0[1] + 0.75, za), (0.06, 1.5, 0.06), chord)


# ---------------------------------------------------------------------------------------
# The conveyor's foot: its lower length, from the top bench up to the crusher's head.
FOOT_RUN = 26.9                       # along the ground, tail to head (tools/make_quarry_pit.py turns it)
FOOT_RISE = 4.2                       # the belt's rise over that run
TAIL_Y = 6.0                          # the belt's height over the ground at the tail drum: high enough that the
                                      # truss clears the rim's lip where it crosses it (Windows 115: at 1.0 the belt
                                      # ran 1.1 m inside the lip, tools/check_quarry_ground.py G3); the head stays 10.2 up
RAIL_HALF = 0.9
STAIR_STEP = (0.4, 0.25)              # the stair up to the tail: each step's run and rise
STAIR_Z = (2.3, 3.3)                  # its width, beside the belt on +z, clear of the hopper's side (z 2.0)

m = start()
c = Build("conveyor_foot")
a = (0.0, TAIL_Y, 0.0)
e = (FOOT_RUN, TAIL_Y + FOOT_RISE, 0.0)
truss(c, a, e, RAIL_HALF, m, m["paint"], n=12)
# the tail: its drum's frame on concrete footings (a trestle of four legs), and the feed hopper over it
for z in (-1.1, 1.1):
    c.box((0.2, 0.15, z), (1.4, 0.3, 0.5), m["concrete"], solid=True)
    for x in (-0.3, 0.7):
        c.box((x, TAIL_Y / 2 + 0.15, z), (0.2, TAIL_Y - 0.3, 0.2), m["steel"], solid=True)
for k in range(1, 4):                                                                     # the trestle's braces
    y = TAIL_Y * k / 4
    for z in (-1.1, 1.1):
        c.beam((-0.3, y - 0.6, z), (0.7, y + 0.6, z), 0.06, 0.06, m["steel"])
c.box((-0.2, TAIL_Y, 0), (0.7, 0.7, 2.2), m["steel"], solid=True)                         # the tail drum's housing
HOP = TAIL_Y - 1.0                                                                        # the hopper rides up with the tail
c.slab([(-2.6, -2.0), (1.2, -2.0), (1.2, 2.0), (-2.6, 2.0)], 1.6 + HOP, 3.6 + HOP, m["rust"], solid=True,
       top_y=[3.9 + HOP] * 4)                                                             # the hopper's box
for x0, x1 in ((-2.6, -2.4), (1.0, 1.2)):
    for z in (-1.8, 1.8):
        c.box(((x0 + x1) / 2, (1.6 + HOP) / 2, z), (0.2, 1.6 + HOP, 0.2), m["steel"], solid=True)   # its four legs
c.box((-0.7, 3.95 + HOP, 0), (3.4, 0.1, 3.6), m["dark"])                                  # its mouth, dark
# a steel stair up the trestle's side to a landing at the belt's tail, so the belt is still walked up from the bench
n_steps = int(round(TAIL_Y / STAIR_STEP[1]))
sz, sw = (STAIR_Z[0] + STAIR_Z[1]) / 2, STAIR_Z[1] - STAIR_Z[0]
for k in range(n_steps):
    top = STAIR_STEP[1] * (k + 1)
    x = -n_steps * STAIR_STEP[0] + STAIR_STEP[0] * (k + 0.5)
    c.box((x, top - 0.05, sz), (STAIR_STEP[0], 0.1, sw), m["steel_light"])               # the tread, drawn only
c.beam((-n_steps * STAIR_STEP[0], 0.0, sz), (0.0, TAIL_Y, sz), sw, 0.12, m["steel"], solid=True, seen=False)  # the ramp a body
                                                                                          # walks up, unseen (as art/mill.py's stairs)
for z in STAIR_Z:                                                                         # the two stringers under the treads
    c.beam((-n_steps * STAIR_STEP[0], 0.0, z), (0.0, TAIL_Y - 0.1, z), 0.08, 0.25, m["steel"])
c.box((0.8, TAIL_Y - 0.05 + 0.06, (0.6 + STAIR_Z[1]) / 2), (1.6, 0.1, STAIR_Z[1] - 0.6), m["steel_light"], solid=True)   # the landing,
                                                                                          # from where the ramp's top ends (0.06 over TAIL_Y)
c.beam((-n_steps * STAIR_STEP[0], 0.9, STAIR_Z[1]), (0.0, TAIL_Y + 0.9, STAIR_Z[1]), 0.05, 0.05, m["steel_light"])  # its handrail
# the transfer tower at the head: four legs to a deck round the joint, and a boxed chute
hx, hy = e[0], e[1]
for dx in (-1.4, 1.4):
    for dz in (-1.6, 1.6):
        c.box((hx + dx, (hy - 0.6) / 2, dz), (0.3, hy - 0.6, 0.3), m["steel"], solid=True)
c.box((hx, hy - 0.75, 0), (3.4, 0.3, 3.8), m["steel"], solid=True)                        # the deck
c.box((hx + 0.3, hy + 1.2, 0), (1.8, 2.4, 2.2), m["rust"], solid=True)                    # the chute's box over the joint
for k in range(4):
    y = (hy - 0.6) * (k + 0.5) / 4
    c.beam((hx - 1.4, y, -1.6), (hx + 1.4, y + 1.2, 1.6), 0.08, 0.08, m["steel"])
c.done("Stanehollow's conveyor, its lower length: a truss from its tail and feed hopper on the top bench up to a transfer tower at the "
       "crusher's head, the belt a walkable slope, its rails drawn for the grind. Zero on the ground under the tail, rising along +x. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((FOOT_RUN / 2, 5, 0)))


# ---------------------------------------------------------------------------------------
# The Drift's headwall, bricked up until the metro reaches it (Windows 84, Part 5 item 12).
HEADWALL_BACK = 9.0                   # the wall's face is this far behind zero (-x)
HEADWALL_W, HEADWALL_H, HEADWALL_T = 12.0, 9.0, 2.0
ARCH_W, ARCH_SPRING = 6.4, 4.2

m = start()
h = Build("drift_headwall")
fx = -HEADWALL_BACK
h.box((fx - HEADWALL_T / 2, HEADWALL_H / 2, 0), (HEADWALL_T, HEADWALL_H, HEADWALL_W), m["stone"], solid=True)
h.box((fx + 0.15, HEADWALL_H + 0.2, 0), (HEADWALL_T + 0.6, 0.4, HEADWALL_W + 0.6), m["stone_dark"], solid=True)   # the coping
h.arch("z", fx + 0.05, 0.0, ARCH_W, 0.0, ARCH_SPRING, m["brick"], m["stone_dark"], depth=0.25, ring=0.5)          # the arch, bricked
for k in range(9):                                                                       # brick courses drawn on the fill
    y = 0.4 + k * 0.6
    if y < ARCH_SPRING + ARCH_W / 2 - 0.4:
        half = ARCH_W / 2 if y < ARCH_SPRING else math.sqrt(max(0.0, (ARCH_W / 2) ** 2 - (y - ARCH_SPRING) ** 2))
        h.box((fx + 0.2, y, 0), (0.02, 0.04, 2 * half - 0.2), m["stone_dark"])
for s in (-1, 1):                                                                        # wing walls, splayed out into the face
    z0 = s * HEADWALL_W / 2
    h.beam((fx, HEADWALL_H / 2, z0), (fx + 3.2, HEADWALL_H / 2, z0 + s * 3.0), 1.2, HEADWALL_H, m["stone"], solid=True)
h.box((fx + 0.6, 0.15, 0), (1.2, 0.3, ARCH_W + 1.0), m["concrete_dark"])                 # the old sill
h.done("The Drift's headwall at Stanehollow's pit, bricked up until the metro reaches it: stone, 12 m wide, 9 m high, a round arch filled "
       "with brick, wing walls. Zero on the bench in front of it, the face 9 m behind zero along -x. Solid shape: 'solid-colonly'.",
       shots=(("front", 70, 10), ("back", 250, 10)), middle=bl((fx, 4.5, 0)))


# ---------------------------------------------------------------------------------------
# The magazine: a stone hut 3 m square, walked into.
MAG_S, MAG_H, MAG_T = 3.0, 2.7, 0.4
MAG_DOOR = 1.0

m = start()
g = Build("quarry_magazine")
S = MAG_S / 2
g.wall("x", -S + MAG_T / 2, -S, S, MAG_H, m["stone"], thick=MAG_T)                         # back (north)
g.wall("x", S - MAG_T / 2, -S, S, MAG_H, m["stone"], thick=MAG_T, gaps=[(0.0, MAG_DOOR, 0.0, 2.0)])   # front, the door
g.wall("z", -S + MAG_T / 2, -S + MAG_T, S - MAG_T, MAG_H, m["stone"], thick=MAG_T)
g.wall("z", S - MAG_T / 2, -S + MAG_T, S - MAG_T, MAG_H, m["stone"], thick=MAG_T)
g.box((0, MAG_H + 0.15, 0), (MAG_S + 0.4, 0.3, MAG_S + 0.4), m["concrete_dark"], solid=True)   # the roof
g.box((0, 0.03, 0), (MAG_S - 2 * MAG_T, 0.06, MAG_S - 2 * MAG_T), m["concrete_dark"])        # the floor
# the iron door, swung open flat against the front, to the east of the doorway
g.box((MAG_DOOR / 2 + MAG_DOOR / 2 + 0.02, 1.0, S + 0.05), (MAG_DOOR, 2.0, 0.06), m["iron"], solid=True)
for y in (0.4, 1.6):
    g.box((MAG_DOOR / 2 + 0.05, y, S + 0.09), (0.1, 0.12, 0.04), m["iron"])                 # hinges
g.box((0, 2.25, S + 0.03), (MAG_DOOR + 0.3, 0.2, 0.08), m["stone_dark"])                    # the lintel
g.box((-0.6, 2.0, S + 0.04), (0.4, 0.4, 0.02), m["sign_edge"])                               # a red diamond (no words)
g.done("Stanehollow's powder magazine: a stone hut 3 m square, its iron door swung open, walked into. Zero on the ground at its middle, "
       "the door in the +z face. Solid shape: 'solid-colonly'.", shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 1.4, 0)))


# ---------------------------------------------------------------------------------------
# A wrecked drill rig.
m = start()
d = Build("drill_rig")
for z in (-1.1, 1.1):
    d.box((0, 0.45, z), (5.2, 0.9, 0.7), m["rubber"], solid=True)                           # the tracks
    for k in range(9):
        d.box((-2.4 + k * 0.6, 0.92, z), (0.25, 0.06, 0.72), m["steel"])
d.box((0, 1.25, 0), (4.6, 0.7, 2.0), m["rust"], solid=True)                                 # the body
d.box((-1.3, 2.3, 0.3), (1.6, 1.4, 1.4), m["paint"], solid=True)                            # the cab
d.box((-0.49, 2.4, 0.3), (0.02, 0.9, 1.1), m["glass"])
d.box((1.2, 1.9, 0), (1.8, 0.6, 1.6), m["rust_dark"], solid=True)                           # the engine box
# the mast, fallen: lying from the body's back across the ground, its head on a rock
d.beam((2.2, 1.6, -0.2), (11.5, 0.35, -2.6), 0.6, 0.6, m["paint"], solid=True)
for k in range(8):
    t = (k + 0.5) / 8
    p = (2.2 + 9.3 * t, 1.6 - 1.25 * t, -0.2 - 2.4 * t)
    d.box(p, (0.08, 0.8, 0.8), m["rust"])
d.box((11.8, 0.25, -2.7), (1.2, 0.5, 1.0), m["stone_dark"], solid=True)
d.done("Stanehollow's wrecked drill rig: a tracked base and cab, rusted, its mast fallen beside it. Zero on the ground at the base's middle, "
       "along x. Solid shape: 'solid-colonly'.", shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((4, 1.2, -1)))


# ---------------------------------------------------------------------------------------
# Cut blocks 2 x 1 x 1 m, stacked in three steps.
BLOCK = (1.0, 1.0, 2.0)                # x, y, z of one block (its 2 m along z)

m = start()
k = Build("cut_stack")
for layer, count in enumerate((3, 2, 1)):
    for i in range(count):
        x = -1.0 + layer * 1.0 + i * 1.0
        for z in (-1.02, 1.02):
            tone = m["stone"] if (i + layer + (z > 0)) % 2 else m["stone_dark"]
            k.box((x, layer + 0.5, z), (BLOCK[0] - 0.04, BLOCK[1] - 0.02, BLOCK[2] - 0.04), tone, solid=True)
k.done("Stanehollow's cut blocks, 2 x 1 x 1 m, stacked in three steps rising along +x. Zero on the ground at the stack's middle. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 30, 15), ("back", 210, 15)), middle=bl((0, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The derrick crane on the north rim.
MAST_H = 18.0
JIB_LEN, JIB_PITCH = 22.0, math.radians(30.0)
JIB_FOOT = 1.5
HOOK_DROP = 7.0
LEGS = [(-9.0, -12.0), (9.0, -12.0)]   # where the stiff legs meet the ground (x, z)

m = start()
r = Build("derrick")
for dx in (-0.4, 0.4):
    for dz in (-0.4, 0.4):
        r.box((dx, MAST_H / 2, dz), (0.12, MAST_H, 0.12), m["paint"])
for k2 in range(12):
    y0, y1 = MAST_H * k2 / 12, MAST_H * (k2 + 1) / 12
    r.beam((-0.4, y0, 0.4), (0.4, y1, 0.4), 0.05, 0.05, m["paint"])
    r.beam((0.4, y0, -0.4), (-0.4, y1, -0.4), 0.05, 0.05, m["paint"])
    r.beam((0.4, y0, 0.4), (0.4, y1, -0.4), 0.05, 0.05, m["paint"])
    r.beam((-0.4, y0, -0.4), (-0.4, y1, 0.4), 0.05, 0.05, m["paint"])
r.hit((0, MAST_H / 2, 0), (0.9, MAST_H, 0.9))
r.box((0, 0.4, 0), (2.4, 0.8, 2.4), m["concrete"], solid=True)                              # the mast's footing
for lx, lz in LEGS:
    r.beam((0, MAST_H - 0.3, 0), (lx, 0.6, lz), 0.35, 0.35, m["paint"], solid=True)
    r.box((lx, 0.5, lz), (2.4, 1.0, 2.4), m["concrete"], solid=True)                        # its sleeper block
    r.box((lx, 1.25, lz), (2.0, 0.5, 2.0), m["stone_dark"], solid=True)                     # weighted with cut stone
r.beam((LEGS[0][0], 0.9, LEGS[0][1]), (LEGS[1][0], 0.9, LEGS[1][1]), 0.25, 0.25, m["steel"], solid=True)
tip = (0.0, JIB_FOOT + JIB_LEN * math.sin(JIB_PITCH), JIB_LEN * math.cos(JIB_PITCH))
for dx in (-0.35, 0.35):
    r.beam((dx, JIB_FOOT, 0.3), (dx * 0.3, tip[1], tip[2]), 0.18, 0.18, m["paint"])
r.beam((0, JIB_FOOT, 0.3), tip, 0.7, 0.7, m["paint"], solid=True, seen=False)
for k2 in range(10):
    t0, t1 = k2 / 10, (k2 + 1) / 10
    p0 = (0.35 * (1 - t0 * 0.7), JIB_FOOT + (tip[1] - JIB_FOOT) * t0, 0.3 + (tip[2] - 0.3) * t0)
    p1 = (-0.35 * (1 - t1 * 0.7), JIB_FOOT + (tip[1] - JIB_FOOT) * t1, 0.3 + (tip[2] - 0.3) * t1)
    r.beam(p0, p1, 0.05, 0.05, m["paint"])
r.beam((0, MAST_H, 0), tip, 0.04, 0.04, m["rope"])                                         # the luffing ropes
r.beam((0, MAST_H - 0.6, 0), tip, 0.04, 0.04, m["rope"])
hook = (tip[0], tip[1] - HOOK_DROP, tip[2])
r.beam(tip, (hook[0], hook[1] + 0.3, hook[2]), 0.05, 0.05, m["rope"])
r.box((hook[0], hook[1], hook[2]), (0.4, 0.6, 0.3), m["iron"])
for s in (-1, 1):
    r.beam((hook[0], hook[1] - 0.2, hook[2]), (hook[0] + s * 0.9, hook[1] - 1.2, hook[2]), 0.03, 0.03, m["iron"])
r.box((hook[0], hook[1] - 1.7, hook[2]), (2.0, 1.0, 1.0), m["stone"], solid=True)           # the block hanging
r.box((-2.2, 1.3, -2.6), (2.2, 2.6, 2.6), m["rust"], solid=True)                           # the winch house
r.gable((-2.2, 2.6, -2.6), (2.4, 2.8), 0.5, m["slate"], ridge="x")
r.box((-1.09, 1.0, -2.6), (0.02, 1.9, 0.8), m["iron"])
r.done("Stanehollow's derrick crane: a lattice mast of 18 m on two stiff legs, a jib of 22 m raised 30 degrees along +z, a cut block "
       "hanging, a winch house. Zero on the ground at the mast's foot. Solid shape: 'solid-colonly'.",
       shots=(("front", 60, 15), ("back", 240, 15)), middle=bl((0, 9, 6)))


# ---------------------------------------------------------------------------------------
# The pump house by the water.
PH_W, PH_D, PH_H = 6.0, 4.0, 3.4
PIPE_OUT, PIPE_DROP = 24.0, 6.0
PH_DOOR_X = -1.2

m = start()
p = Build("pump_house")
W2, D2 = PH_W / 2, PH_D / 2
p.wall("x", D2 - 0.15, -W2, W2, PH_H, m["brick"], gaps=[(PH_DOOR_X, 1.0, 0.0, 2.1), (1.4, 1.2, 1.0, 2.2)], thick=0.3)
p.wall("x", -D2 + 0.15, -W2, W2, PH_H, m["brick"], thick=0.3)
p.wall("z", -W2 + 0.15, -D2 + 0.3, D2 - 0.3, PH_H, m["brick"], thick=0.3)
p.wall("z", W2 - 0.15, -D2 + 0.3, D2 - 0.3, PH_H, m["brick"], thick=0.3)
p.box((PH_DOOR_X, 1.05, D2 - 0.12), (1.0, 2.1, 0.08), m["paint_dark"], solid=True)            # the door, shut
p.box((1.4, 1.6, D2 - 0.12), (1.2, 1.2, 0.04), m["glass"], solid=True)                      # the window, boarded behind
p.gable((0, PH_H, 0), (PH_W + 0.5, PH_D + 0.5), 1.4, m["slate"], ridge="x", ends=m["brick"])
p.box((0, 0.05, D2 + 0.6), (PH_W, 0.1, 1.2), m["concrete"])                                # the apron along the front (drawn)
# the pipe: out through the front wall, along the ground on saddles, and down the face into the water
p.beam((1.8, 0.5, D2), (1.8, 0.5, D2 + PIPE_OUT), 0.45, 0.45, m["rust"])
p.beam((1.8, 0.5, D2 + PIPE_OUT), (1.8, 0.5 - PIPE_DROP, D2 + PIPE_OUT + 2.5), 0.45, 0.45, m["rust"])
for k2 in range(6):
    p.box((1.8, 0.15, D2 + 2 + k2 * 4), (0.8, 0.3, 0.3), m["concrete"])
p.done("Stanehollow's pump house: brick, 6 x 4 m, a slate roof, its door shut, its pipe out of the +z face along the ground and down into "
       "the water. Zero on the ground at its middle. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 12), ("back", 210, 12)), middle=bl((0, 2, 4)))


# ---------------------------------------------------------------------------------------
# The slip: drawn only, on the map's ramp.
SLIP_LEN, SLIP_W, SLIP_FALL = 55.0, 8.0, 0.1

m = start()
s = Build("quarry_slip", solid_name=None)
n = 11
for k2 in range(n):
    z0, z1 = SLIP_LEN * k2 / n, SLIP_LEN * (k2 + 1) / n
    tone = m["concrete"] if k2 % 2 else m["concrete_dark"]
    s.beam((0, 0.06 - z0 * SLIP_FALL, z0), (0, 0.06 - z1 * SLIP_FALL, z1), SLIP_W, 0.06, tone)
    for side in (-1, 1):
        s.beam((side * (SLIP_W / 2 + 0.15), 0.16 - z0 * SLIP_FALL, z0), (side * (SLIP_W / 2 + 0.15), 0.16 - z1 * SLIP_FALL, z1), 0.3, 0.25, m["concrete_dark"])
for k2 in range(18):                                                                     # grooves across, for grip
    z = 1.5 + k2 * 1.5
    s.box((0, 0.1 - z * SLIP_FALL, z), (SLIP_W - 0.4, 0.02, 0.12), m["concrete_dark"])
s.done("Stanehollow's slip into the Sump: a concrete slab 8 m wide falling 1 in 10 for 55 m along +z, kerbs and grooves, drawn only. "
       "Zero at its top.", shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, -2.5, 27)))


# ---------------------------------------------------------------------------------------
# A warning sign: no words.
SIGN_H = 2.4

m = start()
w = Build("quarry_sign")
w.box((0, SIGN_H / 2, 0), (0.1, SIGN_H, 0.1), m["steel"], solid=True)
w.box((0, SIGN_H - 0.15, 0.07), (1.2, 1.0, 0.04), m["sign_edge"])
w.box((0, SIGN_H - 0.15, 0.1), (1.08, 0.88, 0.02), m["sign"])
tri = [(-0.4, -0.3), (0.4, -0.3), (0.0, 0.35)]
for i in range(3):                                                                       # a black triangle's edges
    a2, b2 = tri[i], tri[(i + 1) % 3]
    w.beam((a2[0], SIGN_H - 0.15 + a2[1], 0.12), (b2[0], SIGN_H - 0.15 + b2[1], 0.12), 0.01, 0.06, m["sign_ink"])
fy = SIGN_H - 0.25                                                                       # a figure falling off a step
w.box((-0.18, fy - 0.08, 0.12), (0.22, 0.04, 0.01), m["sign_ink"])
w.beam((0.0, fy + 0.12, 0.12), (0.12, fy - 0.05, 0.12), 0.01, 0.05, m["sign_ink"])
w.box((-0.03, fy + 0.17, 0.12), (0.07, 0.07, 0.01), m["sign_ink"])
w.beam((0.12, fy - 0.05, 0.12), (0.2, fy - 0.15, 0.12), 0.01, 0.04, m["sign_ink"])
w.done("Stanehollow's quarry warning sign: a yellow board with a figure falling off a step, no words, on a post. Zero on the ground at "
       "the post, facing +z. Solid shape: 'solid-colonly'.", shots=(("front", 20, 5), ("back", 200, 5)), middle=bl((0, 1.8, 0)))


# ---------------------------------------------------------------------------------------
# The Leap's ledge: a broken concrete slab out over the face.
LIP_ALONG, LIP_OUT, LIP_BACK = 10.0, 4.0, 2.0
LIP_TOP = 0.25

m = start()
L = Build("leap_lip")
L.slab([(-LIP_OUT, -LIP_ALONG / 2 + 0.8), (LIP_BACK, -LIP_ALONG / 2), (LIP_BACK, LIP_ALONG / 2), (-LIP_OUT + 0.6, LIP_ALONG / 2 - 1.2),
        (-LIP_OUT - 0.4, 1.0), (-LIP_OUT + 0.3, -1.5)], -0.5, LIP_TOP, m["concrete"], solid=True,
       top_y=[LIP_TOP, 0.0, 0.0, LIP_TOP, LIP_TOP, LIP_TOP])                                # its back sunk level with the land: driven onto
for z in (-3.0, 0.5, 3.4):                                                               # cracks, and the rusted bars of its broken edge
    L.box((-1.0, LIP_TOP + 0.005, z), (5.0, 0.01, 0.08), m["concrete_dark"])
for k2 in range(6):
    z = -3.5 + k2 * 1.4
    L.beam((-LIP_OUT + 0.4, 0.0, z), (-LIP_OUT - 0.5, -0.4, z + 0.2), 0.03, 0.03, m["rust"])
L.done("The Leap's ledge at Stanehollow's pit: a broken concrete slab 10 m along the edge, 4 m of it out over the face. Zero on the "
       "ground at its back middle; the pit to -x. Solid shape: 'solid-colonly'.", shots=(("front", 60, 20), ("back", 240, 20)),
       middle=bl((-1, 0, 0)))
