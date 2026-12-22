"""Oxgate's covered hopper: the freight train's second kind of car, for the cereal works' grain and
the glass works' sand. An original three-bay covered hopper, after no real railway; nothing lettered.

Run with:  python3 art/build.py oxgate_hopper
Writes mods/base/models/oxgate_hopper.glb and its record to art/data/.

15.0 m over the couplers (the plan's car length), 3.2 m wide, 4.5 m to the roof walk. Straight
sides, a slope sheet over each truck, three hopper bays underneath with their outlet gates, a
long trough hatch down the roof with a walk either side. Not alike side to side or end to end: the
hand brake is on the B end (Blender -Y) only, the side ladders are on opposite corners and reach
the roof walk, the middle bay's gate on the left is half open and has dribbled on its own side,
and the right side carries pale streaks where grain spilled from the hatch.

Walk-on: an end platform at each end, 1.25 m over the rail, reached by two sill steps at its
corners (rises under 0.5 m, the most the body steps up), with a rail across its end; the roof walk
is reached by the side ladders. The inside is shut, as a loaded car is.

Axes like the boxcar and the engine: zero on the rail's top in the middle, the A end towards
Blender +Y (the game's -z), the B end (the brake) towards -Y.

Parts:
  body              the car.
  solid-colonly     what is stood on and bumped into; hangs from body.
  bogie_a, bogie_b  the trucks, origin at the pivot; axle_<a|b>_<1|2> each wheelset, on its axle.
Markers: coupler_a / coupler_b.

Roles: "paint" (the body: the game may tint it), "streak", "rust", "roof", "under", "metal",
"wheel", "rail" (grab irons, ladders, platform rails), "walk", "dark".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()
C = {
    "paint": "#b4b3ab", "streak": "#d6cfb9", "rust": "#8a5a3c", "roof": "#a3a29a", "under": "#262524",
    "metal": "#56595b", "wheel": "#3a3937", "rail": "#e2c25a", "walk": "#3c3c3a", "dark": "#151515",
}
m = {r: oc.mat(r, c, rough=0.8) for r, c in C.items()}

END = 7.0                     # the body's ends
HW = 1.6
TOP = 4.1                     # the sides' top
LOW = 1.5                     # the sides' bottom between the slope sheets
KNEE = 5.2                    # where a slope sheet meets the side's bottom
ENDLOW = 2.6                  # the side's bottom at the end
PLAT = 1.25                   # the end platforms' top
PIVOT = 5.55
AX = 0.89
WR = 0.46

body = oc.Part("body", (0, 0, 0))
solid = oc.Part("solid-colonly", (0, 0, 0), parent=body)


def box(c, s, mat, hit=False, part=None):
    (part or body).box(c, s, m[mat])
    if hit:
        solid.box(c, s, m["paint"])


# ---- the sides: one plate each, its bottom edge rising over the trucks ----------------------------
outline = [(-END, TOP), (END, TOP), (END, ENDLOW), (KNEE, LOW), (-KNEE, LOW), (-END, ENDLOW)]
for sx in (-1, 1):
    body.plate(sx * HW, outline, 0.06, m["paint"], sx)
    solid.plate(sx * HW, outline, 0.06, m["paint"], sx)
    for k in range(9):                                            # side posts
        y = -END + 0.6 + k * (2 * END - 1.2) / 8
        z0 = LOW if abs(y) <= KNEE else LOW + (abs(y) - KNEE) / (END - KNEE) * (ENDLOW - LOW)
        box((sx * (HW + 0.02), y, (z0 + TOP) / 2), (0.05, 0.1, TOP - z0), "paint")
    box((sx * (HW + 0.03), 0, TOP - 0.06), (0.07, 2 * END, 0.12), "paint")           # top chord
    box((sx * (HW + 0.03), 0, LOW + 0.06), (0.07, 2 * KNEE, 0.12), "paint")          # bottom chord
# the ends and their slope sheets, and the slope sheets' own sides
for e in (-1, 1):
    y = e * END
    box((0, y - e * 0.03, (ENDLOW + TOP) / 2), (2 * HW, 0.06, TOP - ENDLOW), "paint", hit=True)
    body.loft((y, ENDLOW - 0.04, ENDLOW + 0.02, HW), (e * KNEE, LOW - 0.04, LOW + 0.02, HW), m["paint"])
    solid.loft((y, ENDLOW - 0.04, ENDLOW + 0.02, HW), (e * KNEE, LOW - 0.04, LOW + 0.02, HW), m["paint"])
    for k in range(3):
        box((0, y + e * 0.02, ENDLOW + 0.35 + k * 0.45), (2 * HW - 0.4, 0.04, 0.08), "paint")
# ---- three hopper bays between the trucks, each with its outlet and gate -------------------------
BAYS = (-3.1, 0.0, 3.1)
for k, y in enumerate(BAYS):
    body.prism((0, y, 0.62, 0.9, 0.7), (0, y, LOW, 2 * HW - 0.1, 3.0), m["paint"])
    solid.prism((0, y, 0.62, 0.9, 0.7), (0, y, LOW, 2 * HW - 0.1, 3.0), m["paint"])
    box((0, y, 0.55), (1.1, 0.85, 0.16), "under")                                      # the outlet
    box((0.62, y, 0.55), (0.12, 0.18, 0.18), "metal")                                  # its gate's crank
    gate_open = k == 1
    box((-0.25 if gate_open else 0.0, y, 0.45), (0.9, 0.7, 0.04), "dark")              # the gate, the middle one half open
    if gate_open:
        box((-0.62, y, 0.32), (0.22, 0.4, 0.06), "streak")                             # what it dribbled
box((0, 0, 0.95), (0.45, 2 * END, 0.4), "under")                                        # centre sill

# ---- roof: a crown, a trough hatch down the middle, a walk either side -------------------------------
box((0, 0, TOP + 0.03), (2 * HW + 0.06, 2 * END + 0.06, 0.06), "roof", hit=True)
body.prism((0, 0, TOP + 0.06, 2 * HW + 0.06, 2 * END + 0.06), (0, 0, TOP + 0.2, 2 * HW - 0.5, 2 * END), m["roof"])
box((0, 0, TOP + 0.27), (0.62, 2 * END - 0.8, 0.16), "roof")
for k in range(10):                                                                     # hatch lids, one left propped
    y = -END + 0.85 + k * 1.33
    if k == 6:
        body.beam((0.33, y, TOP + 0.39), (0.6, y, TOP + 0.95), 0.9, 0.04, m["roof"])
        box((0, y, TOP + 0.355), (0.5, 1.1, 0.01), "dark")
    else:
        box((0, y, TOP + 0.37), (0.7, 1.22, 0.04), "roof")
for sx in (-1, 1):
    box((sx * 0.85, 0, TOP + 0.24), (0.55, 2 * END - 0.4, 0.04), "walk", hit=True)    # walks
    for k in range(18):
        box((sx * 0.85, -END + 0.6 + k * 0.75, TOP + 0.265), (0.55, 0.02, 0.012), "dark")
# grain streaks down the right side from the hatch line
for y, ln in ((-4.6, 1.3), (-1.8, 0.9), (2.3, 1.6), (4.4, 0.7)):
    box((-(HW + 0.008), y, TOP - ln / 2), (0.01, 0.18, ln), "streak")
    box((-(HW + 0.01), y + 0.35, TOP - ln / 3), (0.01, 0.1, ln * 0.66), "streak")
box((HW + 0.008, 3.7, LOW + 0.6), (0.01, 0.9, 0.5), "rust")                            # a rusty patch, left side

# ---- end platforms, steps, couplers, the brake ---------------------------------------------------------
parts = [body, solid]
for e in (-1, 1):
    y = e * END
    box((0, y + e * 0.05, PLAT - 0.05), (2 * HW, 0.75, 0.1), "walk", hit=True)          # the platform's grating
    box((0, y + e * 0.05, PLAT - 0.25), (0.5, 0.9, 0.3), "under")                       # stub sill
    box((0, y + e * 0.55, 0.9), (0.3, 0.5, 0.26), "metal")
    box((0, y + e * 0.75, 0.9), (0.34, 0.12, 0.32), "metal")
    oc.marker("coupler_" + ("a" if e > 0 else "b"), (0, y + e * 0.7, 0.9), body)
    box((0, y + e * 0.4, PLAT + 1.0), (2 * HW - 0.2, 0.05, 0.05), "rail", hit=True)     # the rail across the end
    for x in (-HW + 0.12, HW - 0.12):
        box((x, y + e * 0.4, PLAT + 0.5), (0.05, 0.05, 1.0), "rail")
        box((x, y + e * 0.05, PLAT + 0.5), (0.05, 0.05, 1.0), "rail")
        box((x, y + e * 0.22, PLAT + 1.0), (0.05, 0.4, 0.05), "rail")
    for sx in (-1, 1):                                                                  # two sill steps at each corner
        for z, out in ((0.42, 0.32), (0.84, 0.18)):
            box((sx * (HW + out / 2 - 0.05), y + e * 0.1, z), (out, 0.5, 0.05), "rail", hit=True)
        body.beam((sx * (HW + 0.25), y + e * 0.1, 0.4), (sx * (HW - 0.02), y + e * 0.1, PLAT - 0.1), 0.04, 0.05, m["metal"])
    body.beam((0.4, y + e * 0.3, 0.75), (0.45, y + e * 0.5, 0.45), 0.06, 0.06, m["dark"])  # air hose, one side
yb = -END - 0.05
body.lathe((-0.75, yb), [(PLAT, 0.03), (PLAT + 1.9, 0.03)], 6, m["metal"])
for k in range(12):
    a0, a1 = math.tau * k / 12, math.tau * (k + 1) / 12
    body.beam((-0.75 + 0.28 * math.cos(a0), yb - 0.06, PLAT + 2.0 + 0.28 * math.sin(a0)),
              (-0.75 + 0.28 * math.cos(a1), yb - 0.06, PLAT + 2.0 + 0.28 * math.sin(a1)), 0.04, 0.04, m["dark"])
body.beam((-1.03, yb - 0.06, PLAT + 2.0), (-0.47, yb - 0.06, PLAT + 2.0), 0.03, 0.03, m["dark"])
# end ladders (on the A end's left and the B end's right) and side ladders to the roof on opposite corners
for e, sx in ((1, 1), (-1, -1)):
    y = e * (END + 0.02)
    for k in range(6):
        box((sx * 1.15, y + e * 0.04, ENDLOW + 0.1 + k * 0.28), (0.45, 0.03, 0.03), "rail")
    for dx in (-0.22, 0.22):
        box((sx * 1.15 + dx, y + e * 0.03, (ENDLOW + TOP + 0.6) / 2), (0.03, 0.05, TOP + 0.6 - ENDLOW), "rail")
for sx, y in ((1, END - 0.35), (-1, -END + 0.35)):
    for k in range(8):
        box((sx * (HW + 0.1), y, 2.0 + k * 0.32), (0.03, 0.42, 0.03), "rail")
    for dy in (-0.21, 0.21):
        box((sx * (HW + 0.08), y + dy, (1.9 + TOP + 0.6) / 2), (0.05, 0.03, TOP + 0.6 - 1.9), "rail")

# ---- trucks ---------------------------------------------------------------------------------------------
for tag, py in (("a", PIVOT), ("b", -PIVOT)):
    bg = oc.Part("bogie_" + tag, (0, py, 0.8), parent=body)
    for sx in (-1, 1):
        bg.prism((sx * 0.98, py, 0.38, 0.14, 2.5), (sx * 0.98, py, 0.72, 0.14, 1.9), m["under"])
        bg.box((sx * 0.98, py, 0.55), (0.18, 0.5, 0.3), m["dark"])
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

oc.export("oxgate_hopper", parts, notes=(
    "Oxgate covered hopper: an original three-bay covered hopper, 15.0 m over the couplers, 3.2 m wide, 4.5 m to the "
    "roof walk. Zero on the rail in the middle; A end to Blender +Y, brake on the B end. End platforms 1.25 m up with "
    "two sill steps a corner; side ladders to the roof walk on opposite corners. Solid 'solid-colonly' hangs from the "
    "body. Parts: body, solid-colonly, bogie_a/b, axle_<a|b>_<1|2>. Markers: coupler_a/b."))
oc.preview("oxgate_hopper", (3.2, 15.0, 4.5), shots=(("front", 58, 12), ("back", 238, 12)), middle=(0, 0, 2.2))
