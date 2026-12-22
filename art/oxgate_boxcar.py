"""Oxgate's boxcar: the first of the freight train's two kinds of car. An original 50-foot outside-post
boxcar, after no real railway; nothing lettered (the panel where a road's name would go is blank).

Run with:  python3 art/build.py oxgate_boxcar
Writes mods/base/models/oxgate_boxcar.glb and its record to art/data/.

15.0 m over the couplers (the plan's car length), 3.15 m wide, 4.6 m to the roof walk. Two trucks
of two axles. Not alike side to side or end to end: the hand brake and its wheel are on the B end
(Blender -Y) only, the side ladders are on opposite corners, the left door stands slid back
towards the A end and the right one is shut, and one side has a patch of newer paint.

Walk-in: the open door gives 2.75 m clear and 2.9 m high onto a plank floor 1.1 m over the rail,
reached by a two-tread loading step hung under the doorway (each rise under 0.5 m, the most the
body steps up). Inside, a few pallets of cartons at the ends; the middle is clear.

Axes like the metro car and the engine: zero on the rail's top in the middle, the A end towards
Blender +Y (the game's -z), the B end (the brake) towards -Y.

Parts:
  body              the car: underframe, floor, sides, ends, roof, ladders, brake, load.
  solid-colonly     what is stood on and bumped into; hangs from body.
  door_l, door_r    the sliding doors, origin at each one's middle where it stands (door_l slid open
                    2.75 m towards +Y; door_r shut). The game may slide them along y.
  bogie_a, bogie_b  the trucks, origin at the pivot; axle_<a|b>_<1|2> each wheelset, on its axle.
Markers: coupler_a / coupler_b.

Roles: "paint" (the body: the game may tint it), "patch", "roof", "under", "metal", "wheel", "rail"
(grab irons and ladders), "floor", "lining", "load", "load_b", "dark".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()
C = {
    "paint": "#7a3427", "patch": "#8e4433", "roof": "#5c3a31", "under": "#232221", "metal": "#55585a",
    "wheel": "#3a3937", "rail": "#c9b07a", "floor": "#7d6448", "lining": "#9a8466", "load": "#c8b48a",
    "load_b": "#8a6f4c", "dark": "#141414", "blank": "#d8d2c4",
}
m = {r: oc.mat(r, c, rough=0.8) for r, c in C.items()}

END = 7.1                     # the body's ends
HW = 1.575                    # half the width over the sides
FLOOR = 1.1                   # the floor's top over the rail
TOPS = 4.45                   # the sides' top
PIVOT = 5.0
AX = 0.89                     # half the axle spacing
WR = 0.46
DOOR_Y, DOOR_W, DOOR_H = 0.0, 3.0, 2.95
OPEN = 2.75                   # how far door_l stands slid towards +Y

body = oc.Part("body", (0, 0, 0))
solid = oc.Part("solid-colonly", (0, 0, 0), parent=body)


def box(c, s, mat, hit=False, part=None, faces=None):
    (part or body).box(c, s, m[mat], faces=faces)
    if hit:
        solid.box(c, s, m["paint"])


# ---- underframe, floor, ends -----------------------------------------------------------------
box((0, 0, FLOOR - 0.12), (2 * HW, 2 * END, 0.24), "under", hit=True)          # floor and its frame
box((0, 0, FLOOR + 0.005), (2 * HW - 0.14, 2 * END - 0.14, 0.02), "floor")
for k in range(15):
    box((0, -END + 0.5 + k * 0.94, FLOOR + 0.016), (2 * HW - 0.16, 0.015, 0.004), "dark")   # plank joints
box((0, 0, FLOOR - 0.45), (0.5, 2 * END, 0.42), "under")                          # centre sill
for sx in (-1, 1):
    box((sx * (HW - 0.02), 0, FLOOR - 0.18), (0.05, 2 * END, 0.3), "paint")     # side sill
for e in (-1, 1):
    y = e * END
    box((0, y + e * 0.25, 0.9), (0.3, 0.5, 0.26), "metal")
    box((0, y + e * 0.45, 0.9), (0.34, 0.12, 0.32), "metal")
    oc.marker("coupler_" + ("a" if e > 0 else "b"), (0, y + e * 0.4, 0.9), body)
    box((0, y - e * 0.03, (FLOOR + TOPS) / 2), (2 * HW, 0.07, TOPS - FLOOR), "paint", hit=True,
        faces={"front" if e > 0 else "back": m["lining"]})                 # the inner face
    for k in range(7):                                                       # the end's ribs
        z = FLOOR + 0.35 + k * 0.45
        box((0, y + e * 0.03, z), (2 * HW - 0.3, 0.05, 0.16), "paint")
    body.beam((-0.35, y + e * 0.3, 0.75), (-0.42, y + e * 0.5, 0.45), 0.06, 0.06, m["dark"])   # air hose, one side
    for sx in (-1, 1):                                                       # end grab irons and sill steps
        box((sx * (HW - 0.15), y + e * 0.12, 0.55), (0.3, 0.25, 0.04), "rail")
        for k in range(3):
            box((sx * (HW - 0.35), y + e * 0.1, 1.5 + k * 0.45), (0.4, 0.03, 0.03), "rail")
# the hand brake on the B end only: a staff, a wheel, a little platform
yb = -END - 0.12
box((0.55, yb - 0.05, FLOOR + 0.1), (0.9, 0.35, 0.04), "metal")
body.lathe((0.55, yb), [(FLOOR - 0.3, 0.03), (FLOOR + 2.2, 0.03)], 6, m["metal"])
for k in range(12):
    a0, a1 = math.tau * k / 12, math.tau * (k + 1) / 12
    body.beam((0.55 + 0.3 * math.cos(a0), yb - 0.08, FLOOR + 2.3 + 0.3 * math.sin(a0)),
              (0.55 + 0.3 * math.cos(a1), yb - 0.08, FLOOR + 2.3 + 0.3 * math.sin(a1)), 0.04, 0.04, m["dark"])
body.beam((0.25, yb - 0.08, FLOOR + 2.3), (0.85, yb - 0.08, FLOOR + 2.3), 0.03, 0.03, m["dark"])
body.beam((0.55, yb - 0.08, FLOOR + 2.0), (0.55, yb - 0.08, FLOOR + 2.6), 0.03, 0.03, m["dark"])

# ---- sides: a sheet with posts outside it, an opening for each door ----------------------------
def side(sx):
    x = sx * (HW - 0.035)
    y0, y1 = DOOR_Y - DOOR_W / 2, DOOR_Y + DOOR_W / 2
    for a, b in ((-END, y0), (y1, END)):
        box((x, (a + b) / 2, (FLOOR + TOPS) / 2), (0.07, b - a, TOPS - FLOOR), "paint", hit=True,
            faces={"right" if sx > 0 else "left": m["lining"]})
    box((x, DOOR_Y, (FLOOR + DOOR_H + TOPS) / 2 + 0.0), (0.07, DOOR_W, TOPS - FLOOR - DOOR_H), "paint", hit=True)
    posts = [y for y in [-END + 0.12 + k * 0.92 for k in range(16)] if not (y0 - 0.2 < y < y1 + 0.2)]
    for y in posts:
        box((sx * (HW + 0.01), y, (FLOOR + TOPS) / 2 - 0.05), (0.06, 0.1, TOPS - FLOOR - 0.1), "paint")
    box((sx * (HW + 0.02), 0, TOPS - 0.05), (0.08, 2 * END, 0.1), "paint")          # top chord
    box((sx * (HW + 0.03), DOOR_Y + (OPEN if sx > 0 else 0) / 2, FLOOR + DOOR_H + 0.12), (0.06, DOOR_W + OPEN + 0.4, 0.08), "metal")   # door track
    box((sx * (HW + 0.03), DOOR_Y + (OPEN if sx > 0 else 0) / 2, FLOOR - 0.06), (0.06, DOOR_W + OPEN + 0.4, 0.08), "metal")


side(1)
side(-1)
# the blank name panel on each side, and on the right a newer patch of paint
for sx in (-1, 1):
    box((sx * (HW + 0.045), -4.4, 3.4), (0.01, 2.4, 0.7), "blank")
    box((sx * (HW + 0.045), 4.6, 2.0), (0.01, 1.2, 0.5), "blank")
box((-(HW + 0.04), 2.9, 2.5), (0.01, 1.5, 1.4), "patch")
# side ladders on opposite corners
for sx, y in ((1, END - 0.35), (-1, -END + 0.35)):
    for k in range(6):
        box((sx * (HW + 0.09), y, 0.5 + k * 0.46), (0.03, 0.42, 0.03), "rail")
    for dy in (-0.2, 0.2):
        box((sx * (HW + 0.07), y + dy, 1.65), (0.05, 0.03, 2.4), "rail")

# ---- roof ------------------------------------------------------------------------------------------
box((0, 0, TOPS + 0.04), (2 * HW + 0.06, 2 * END + 0.06, 0.08), "roof", hit=True)
body.prism((0, 0, TOPS + 0.08, 2 * HW + 0.06, 2 * END + 0.06), (0, 0, TOPS + 0.18, 2 * HW - 0.6, 2 * END), m["roof"])
for k in range(1, 15):
    box((0, -END + k * (2 * END / 15), TOPS + 0.17), (2 * HW - 0.7, 0.06, 0.04), "roof")

# ---- the doors ------------------------------------------------------------------------------------
parts = [body, solid]
for sx, tag in ((1, "l"), (-1, "r")):
    y = DOOR_Y + (OPEN if sx > 0 else 0.0)
    d = oc.Part("door_" + tag, (sx * (HW + 0.08), y, FLOOR + DOOR_H / 2), parent=body)
    d.box((sx * (HW + 0.08), y, FLOOR + DOOR_H / 2), (0.06, DOOR_W + 0.1, DOOR_H + 0.08), m["paint"])
    for dy in (-1.1, -0.35, 0.4, 1.15):
        d.box((sx * (HW + 0.115), y + dy, FLOOR + DOOR_H / 2), (0.02, 0.06, DOOR_H), m["paint"])
    d.box((sx * (HW + 0.12), y - DOOR_W / 2 + 0.25, FLOOR + 1.3), (0.04, 0.05, 0.9), m["metal"])   # handle bar
    d.box((sx * (HW + 0.12), y + 0.8, FLOOR + 1.1), (0.02, 0.35, 0.25), m["blank"])                # a card holder
    solid.box((sx * (HW + 0.08), y, FLOOR + DOOR_H / 2), (0.06, DOOR_W + 0.1, DOOR_H + 0.08), m["paint"])
    parts.append(d)
# the loading step under the open doorway: two treads, rises 0.35, 0.4 and 0.35 from the ballast
for k, (z, out) in enumerate(((0.35, 0.62), (0.75, 0.36))):
    box((HW + out / 2 - 0.05, DOOR_Y, z - 0.03), (out, 1.4, 0.06), "metal", hit=True)
    box((HW + out - 0.06, DOOR_Y, z - 0.03), (0.04, 1.4, 0.1), "rail")
for dy in (-0.68, 0.68):
    body.beam((HW + 0.5, DOOR_Y + dy, 0.3), (HW - 0.02, DOOR_Y + dy, FLOOR - 0.15), 0.04, 0.06, m["metal"])

# ---- inside: lining strips and a load at each end, unlike ------------------------------------------
for sx in (-1, 1):
    for z in (FLOOR + 0.9, FLOOR + 2.1):
        for a, b in ((-END + 0.1, -DOOR_W / 2), (DOOR_W / 2, END - 0.1)):
            box((sx * (HW - 0.08), (a + b) / 2, z), (0.03, b - a, 0.08), "under")    # load restraint rails
for y0, rows, cols, h, mat in ((-END + 0.2, 3, 3, 3, "load"), (END - 0.2, 2, 3, 2, "load_b")):
    e = 1 if y0 < 0 else -1
    for i in range(rows):
        for j in range(cols):
            yc = y0 + e * (0.6 + i * 1.25)
            xc = -0.95 + j * 0.95
            box((xc, yc, FLOOR + 0.07), (0.9, 1.15, 0.12), "load_b")                   # pallet
            stack = h - ((i + j) % 2 if mat == "load" else (i * j) % 2)
            box((xc, yc, FLOOR + 0.14 + 0.55 * stack / 2), (0.86, 1.1, 0.55 * stack), mat, hit=True)
            for k in range(1, stack):
                box((xc, yc, FLOOR + 0.14 + 0.55 * k), (0.88, 1.12, 0.012), "dark")

# ---- trucks --------------------------------------------------------------------------------------
for tag, py in (("a", PIVOT), ("b", -PIVOT)):
    bg = oc.Part("bogie_" + tag, (0, py, 0.8), parent=body)
    for sx in (-1, 1):
        bg.prism((sx * 0.98, py, 0.38, 0.14, 2.5), (sx * 0.98, py, 0.72, 0.14, 1.9), m["under"])
        bg.box((sx * 0.98, py, 0.55), (0.18, 0.5, 0.3), m["dark"])                      # springs
        for dy in (-AX, AX):
            bg.box((sx * 0.98, py + dy, WR), (0.2, 0.32, 0.22), m["metal"])
    bg.box((0, py, 0.66), (1.9, 0.4, 0.24), m["under"])
    for k, dy in enumerate((AX, -AX)):
        ax = oc.Part("axle_%s_%d" % (tag, k + 1), (0, py + dy, WR), parent=bg)
        for sx in (-1, 1):
            ax.wheel((sx * 0.72, py + dy, WR), WR, 0.14, m["wheel"], m["metal"], sides=12, outer=sx)
        ax.box((0, py + dy, WR), (1.3, 0.13, 0.13), m["metal"])
        parts.append(ax)
    parts.append(bg)

oc.export("oxgate_boxcar", parts, notes=(
    "Oxgate boxcar: an original 50 ft outside-post boxcar, 15.0 m over the couplers, 3.15 m wide, 4.65 m high, floor "
    "1.1 m over the rail. Zero on the rail in the middle; A end to Blender +Y, brake on the B end. door_l slid open "
    "(2.75 m clear, a two-tread step under it), door_r shut. Solid 'solid-colonly' hangs from the body. Parts: body, "
    "solid-colonly, door_l/r, bogie_a/b, axle_<a|b>_<1|2>. Markers: coupler_a/b."))
oc.preview("oxgate_boxcar", (3.15, 15.0, 4.65), shots=(("front", 58, 12), ("back", 238, 12)), middle=(0, 0, 2.2))
