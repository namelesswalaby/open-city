"""Stanehollow's quarry machines, their moving parts (the PC's item 73): each its own model, so the
block scenes stand it as a node of the drive's name and core/blocks/quarry_drive.gd turns it
(the Mac's Iteration 343). The parts that stand still stay in art/quarry_pit.py (the derrick's
mast and legs, the conveyor's truss) and art/quarry_works.py (the crusher's tower and frame).

Run with:  python art/build.py quarry_machines
Writes these models to mods/base/models/ and their records to art/data/. None has a solid
shape: they move. The node names (quarry_jib, ...) are the scenes'; the meshes inside are
named otherwise, so only the scene's node carries the drive's name (as art/mill.py's wheel).

  derrick_jib       the derrick's jib, 22 m raised 30 degrees along +z, with its luffing ropes up
                    to the mast's head and the hoist rope down from its tip to the hook's rest.
                    Zero on the mast's line at the jib's foot (art/quarry_pit.py JIB_FOOT); it
                    slews about its own up axis. tools/make_quarry_pit.py stands it as quarry_jib.
  derrick_hook      the hook block, a cut block slung under it, and HOOK_PAY metres of rope above
                    it (overlapping the jib's hoist rope at rest, filling the gap when it drops).
                    Zero where the rope meets the block, at rest 0.3 m over HOOK_REST under the jib's tip;
                    it drops 3 m along its own down axis. Stood as quarry_hook, a child of quarry_jib.
  crusher_jaw       the crusher's swing jaw: a ribbed manganese plate hanging from the eccentric
                    shaft, its toggle plate behind. Zero at the shaft (the pivot); the plate hangs
                    down and leans to -z, its face (the ribs) towards -z; it rocks about its own x.
  crusher_flywheel  a flywheel, 1.2 m across, six spokes, a red counterweight so the turn reads.
                    Zero at the axle; it turns about its own x.
  belt_roller       a conveyor's return idler: a drum 1.3 m long between two end bearings, two
                    pale bands so the turn reads. Zero at its middle, its axle along x; it turns
                    about its own x (the scenes turn the node so x lies across the belt).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "paint": "#c98f26", "rope": "#5b5246", "iron": "#2f3133", "steel": "#4c5156", "steel_light": "#7b8186",
    "stone": "#a7a49c", "manganese": "#55524c", "red": "#a8321f", "rubber": "#1b1b1c", "band": "#b9b3a4",
}

# The derrick's numbers: the same as art/quarry_pit.py's (tools/make_quarry_pit.py checks they agree).
MAST_H = 18.0
JIB_LEN, JIB_PITCH = 22.0, math.radians(30.0)
JIB_FOOT = 1.5
HOOK_REST = 7.0                        # the hook's rest under the jib's tip
HOOK_PAY = 3.4                         # rope above the hook block: the drive's 3 m drop and a little over

# The crusher's numbers (art/quarry_works.py JAW_*): the jaw's length and width.
JAW_LONG = 1.0
JAW_WIDE = 1.3
FLY_R = 0.6


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.5 if role in ("steel_light", "band") else 0.85) for role, colour in COLOURS.items()}


TIP = (0.0, JIB_LEN * math.sin(JIB_PITCH), JIB_LEN * math.cos(JIB_PITCH))   # the tip, from the jib's zero

# --- The derrick's jib.
m = start()
j = Build("derrick_jib", solid_name=None)
j.seen.obj.name = "jib_mesh"
for dx in (-0.35, 0.35):
    j.beam((dx, 0, 0.3), (dx * 0.3, TIP[1], TIP[2]), 0.18, 0.18, m["paint"])
for k in range(10):
    t0, t1 = k / 10, (k + 1) / 10
    p0 = (0.35 * (1 - t0 * 0.7), TIP[1] * t0, 0.3 + (TIP[2] - 0.3) * t0)
    p1 = (-0.35 * (1 - t1 * 0.7), TIP[1] * t1, 0.3 + (TIP[2] - 0.3) * t1)
    j.beam(p0, p1, 0.05, 0.05, m["paint"])
j.box((0, 0, 0.15), (1.0, 0.4, 0.5), m["iron"])                              # the jib's foot, on its pin at the mast
j.box((0, TIP[1], TIP[2]), (0.3, 0.5, 0.5), m["iron"])                       # the sheave at the tip
j.beam((0, MAST_H - JIB_FOOT, 0), TIP, 0.04, 0.04, m["rope"])                # the luffing ropes, from the mast's head
j.beam((0, MAST_H - 0.6 - JIB_FOOT, 0), TIP, 0.04, 0.04, m["rope"])
j.beam(TIP, (TIP[0], TIP[1] - HOOK_REST + 0.3, TIP[2]), 0.05, 0.05, m["rope"])    # the hoist rope, down to the hook block's top at rest
j.done("Stanehollow's derrick, its jib: 22 m raised 30 degrees along +z, the luffing ropes up to the mast's head, the hoist rope "
       "down 7 m from the tip. Zero on the mast's line at the jib's foot; it slews about its own up axis. No solid shape: it moves.",
       shots=(("front", 60, 15), ("back", 240, 15)), middle=bl((0, 11, 6)))

# --- The hook block and its load.
m = start()
h = Build("derrick_hook", solid_name=None)
h.seen.obj.name = "hook_mesh"
h.beam((0, HOOK_PAY, 0), (0, 0, 0), 0.042, 0.042, m["rope"])                 # rope paid out above the block
h.box((0, -0.3, 0), (0.4, 0.6, 0.3), m["iron"])                              # the hook block
h.box((0, -0.3, 0.16), (0.3, 0.3, 0.02), m["paint"])
for s in (-1, 1):
    h.beam((0, -0.5, 0), (s * 0.9, -1.5, 0), 0.03, 0.03, m["iron"])          # the slings
h.box((0, -2.0, 0), (2.0, 1.0, 1.0), m["stone"])                             # the cut block hanging
h.done("Stanehollow's derrick, its hook: the hook block, two slings and a cut block, with 3.4 m of rope above. Zero where the rope "
       "meets the block; it drops 3 m along its own down axis. No solid shape: it moves.",
       shots=(("front", 35, 10), ("back", 215, 10)), middle=bl((0, -1, 0)))

# --- The crusher's swing jaw. Zero at the eccentric shaft; the plate hangs and leans to -z.
m = start()
w = Build("crusher_jaw", solid_name=None)
w.seen.obj.name = "jaw_mesh"
LEAN = 0.35                            # how far the plate's foot sits towards -z of its head
foot = (0, -JAW_LONG, -LEAN)
w.beam((0, 0, 0), foot, JAW_WIDE, 0.22, m["steel"])                          # the jaw stock (its back)
for k in range(6):                                                           # the manganese plate's ribs, on the -z face
    x = -JAW_WIDE / 2 + (k + 0.5) * JAW_WIDE / 6
    w.beam((x, -0.1, -0.12 - 0.04), (x, -JAW_LONG + 0.05, -LEAN - 0.12), 0.12, 0.1, m["manganese"])
w.box((0, 0, 0), (JAW_WIDE + 0.2, 0.36, 0.36), m["iron"])                    # its bearing on the shaft
w.beam((0, -JAW_LONG + 0.1, -LEAN + 0.1), (0, -JAW_LONG + 0.25, 0.45), 0.9, 0.08, m["steel_light"])   # the toggle plate behind
w.done("Stanehollow's crusher, its swing jaw: a ribbed plate 1.3 m wide hanging 1 m from the eccentric shaft, a toggle plate behind. "
       "Zero at the shaft; it rocks about its own x. No solid shape: it moves.",
       shots=(("front", 60, 10), ("back", 240, 10)), middle=bl((0, -0.5, -0.2)))

# --- A flywheel. Zero at the axle, which lies along x.
m = start()
f = Build("crusher_flywheel", solid_name=None)
f.seen.obj.name = "flywheel_mesh"
n = 20
for i in range(n):
    a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
    f.beam((0, math.sin(a0) * (FLY_R - 0.07), math.cos(a0) * (FLY_R - 0.07)),
           (0, math.sin(a1) * (FLY_R - 0.07), math.cos(a1) * (FLY_R - 0.07)), 0.18, 0.15, m["iron"])     # the rim
for i in range(6):
    a = math.tau * i / 6
    f.beam((0, math.sin(a) * 0.12, math.cos(a) * 0.12), (0, math.sin(a) * (FLY_R - 0.12), math.cos(a) * (FLY_R - 0.12)),
           0.07, 0.09, m["iron"])                                            # the spokes
for i in range(4):                                                           # the counterweight, a red arc inside the rim
    a0, a1 = 1.0 * i / 4, 1.0 * (i + 1) / 4
    f.beam((0, math.sin(a0) * (FLY_R - 0.2), math.cos(a0) * (FLY_R - 0.2)),
           (0, math.sin(a1) * (FLY_R - 0.2), math.cos(a1) * (FLY_R - 0.2)), 0.16, 0.14, m["red"])
f.box((0, 0, 0), (0.3, 0.26, 0.26), m["steel"])                              # the hub
f.box((0, 0, 0), (0.5, 0.1, 0.1), m["steel_light"])                          # the shaft's end
f.done("Stanehollow's crusher, a flywheel: 1.2 m across, six spokes, a red counterweight. Zero at the axle; it turns about its own x. "
       "No solid shape: it turns.", shots=(("front", 90, 8), ("back", 30, 15)), middle=(0, 0, 0))

# --- A conveyor's return idler. Zero at its middle, its axle along x.
m = start()
r = Build("belt_roller", solid_name=None)
r.seen.obj.name = "roller_mesh"
R_R, R_LONG = 0.09, 1.3
r.seen.wheel(bl((0, 0, 0)), R_R, R_LONG, m["steel"], m["steel"], sides=12, hub_radius=R_R * 0.6)    # the drum
for y in (R_R, -R_R):
    r.box((0, y, 0), (R_LONG - 0.1, 0.035, 0.05), m["band"])                 # two pale strakes along it, so a turn reads
for s in (-1, 1):
    r.box((s * (R_LONG / 2 + 0.05), 0, 0), (0.1, 2 * R_R + 0.02, 2 * R_R + 0.02), m["iron"])   # its end caps
    r.box((s * (R_LONG / 2 + 0.12), 0, 0), (0.06, 0.04, 0.04), m["steel_light"])               # the spindle's ends
r.done("Stanehollow's conveyors, a return idler: a drum 1.3 m long, two pale staves. Zero at its middle, its axle along x; it turns "
       "about its own x. No solid shape: it turns.", shots=(("front", 70, 20), ("back", 250, 20)), middle=(0, 0, 0))
