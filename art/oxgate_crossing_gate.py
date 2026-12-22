"""Oxgate's railroad crossing signal: the mast that stands at each side of the track where Main and
the farm road cross it, with its gate, its flashing lights and its bell. Original design, after no
maker's catalogue; nothing lettered (the crossbuck is white boards and nothing else).

Run with:  python3 art/build.py oxgate_crossing_gate
Writes mods/base/models/oxgate_crossing_gate.glb and its record to art/data/.

A mast 4.9 m high on a concrete footing: the crossbuck at the top with the bell above it, two pairs
of flashing lights on a cross arm facing both ways, and beside the mast the gate's machine with a
7.6 m arm, enough for one side of Main (a lane and its parking) or the whole farm road. The arm
reaches to the model's right (Blender -X) from a pivot 1.05 m up; its short end and counterweight
are on the left, and the relay case stands behind the mast on the left too, with its conduit.

Zero at the foot of the mast. The front (Blender -Y, the game's +Z) faces the traffic the gate is
for: the mast stands at the curb on that traffic's right and the arm comes down across its lane.

Parts:
  post              the mast, footing, crossbuck, cross arm, flashers, bell, machine and relay case.
  solid-colonly     the mast, footing, machine and case, solid; hangs from post (the arm has none).
  arm               the gate arm with its lamps and counterweight, origin at the pivot. Modelled down,
                    level across the lane; raised by turning it 85 degrees about its own Y axis
                    (positive turns the long end up).
Markers: bell (where the bell rings from), lamp_a, lamp_b (the middle of each front flasher).

Roles: "metal" (mast, cross arm, machine), "white" (crossbuck boards, arm bands), "red" (arm bands),
"dark" (flasher backs, hoods), "lamp_a", "lamp_b" (the two flashers each face, lit in turn),
"lamp_tip" (the arm's tip lamp, steady), "bell", "concrete", "case".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()
C = {
    "metal": "#9a9c9a", "white": "#efefe9", "red": "#b3261e", "dark": "#141516", "lamp_a": "#5c1611",
    "lamp_b": "#5c1611", "lamp_tip": "#6a1813", "bell": "#2a2b2c", "concrete": "#a9a59c", "case": "#7f8a80",
}
m = {r: oc.mat(r, c, rough=0.3 if r.startswith("lamp") else 0.7) for r, c in C.items()}

post = oc.Part("post")
solid = oc.Part("solid-colonly", (0, 0, 0), parent=post)

MAST_TOP = 4.9
PIVOT = (-0.42, 0.0, 1.05)
ARM_LEN = 7.6


def pb(c, s, mat):
    post.box(c, s, m[mat])


def disc(part, cx, y0, y1, cz, r, mat, sides=14):
    """A round plate standing across Y (a flasher's back, a lens), from y0 to y1, closed both faces."""
    ring0 = [part._v(cx + r * math.cos(math.tau * k / sides), y0, cz + r * math.sin(math.tau * k / sides)) for k in range(sides)]
    ring1 = [part._v(cx + r * math.cos(math.tau * k / sides), y1, cz + r * math.sin(math.tau * k / sides)) for k in range(sides)]
    slot = part._slot(m[mat])
    lo, hi = (ring0, ring1) if y0 < y1 else (ring1, ring0)
    for ring in (lo, hi[::-1]):
        f = part.bm.faces.new(ring)
        f.material_index = slot
    for k in range(sides):
        j = (k + 1) % sides
        f = part.bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
        f.material_index = slot


def both(c, s, mat):
    pb(c, s, mat)
    solid.box(c, s, m["metal"])


# ---- footing, mast, cap ---------------------------------------------------------------------------
both((0, 0, -0.2), (0.9, 0.9, 0.6), "concrete")
pb((0, 0, 0.12), (0.5, 0.5, 0.06), "metal")                                 # base flange
post.lathe((0, 0), [(0.1, 0.11), (MAST_TOP, 0.09), (MAST_TOP + 0.02, 0.0)], 10, m["metal"])
solid.box((0, 0, MAST_TOP / 2), (0.2, 0.2, MAST_TOP), m["metal"])

# ---- the crossbuck: two boards crossed at right angles, near the top ----------------------------
CB = 4.0
for a in (45, -45):
    r = math.radians(a)
    dx, dz = math.cos(r) * 1.2, math.sin(r) * 1.2
    post.beam((-dx, -0.14, CB - dz), (dx, -0.14, CB + dz), 0.04, 0.23, m["white"])
    post.beam((-dx * 0.98, -0.12, CB - dz * 0.98), (dx * 0.98, -0.12, CB + dz * 0.98), 0.02, 0.27, m["dark"])
pb((0, -0.11, CB), (0.16, 0.05, 0.16), "metal")                             # the clamp

# ---- the bell above it ------------------------------------------------------------------------------
pb((0, 0, MAST_TOP + 0.03), (0.16, 0.16, 0.06), "metal")
post.lathe((0, 0), [(MAST_TOP + 0.06, 0.24), (MAST_TOP + 0.1, 0.22), (MAST_TOP + 0.24, 0.17), (MAST_TOP + 0.33, 0.09), (MAST_TOP + 0.36, 0.0)], 12, m["bell"])
pb((0.06, 0, MAST_TOP + 0.08), (0.05, 0.05, 0.06), "metal")                 # the striker, to one side
oc.marker("bell", (0, 0, MAST_TOP + 0.2), post)

# ---- the cross arm and two pairs of flashers, facing both ways ---------------------------------------
FL = 2.6
pb((0, 0, FL), (1.9, 0.1, 0.1), "metal")
for side, y in ((-1, -0.12), (1, 0.12)):
    for k, x in enumerate((-0.68, 0.68)):
        lamp = "lamp_a" if k == 0 else "lamp_b"
        disc(post, x, y - side * 0.015, y + side * 0.015, FL, 0.46, "dark")                          # round back plate
        disc(post, x, y + side * 0.015, y + side * 0.04, FL, 0.2, "metal")                            # the lamp's rim
        disc(post, x, y + side * 0.04, y + side * 0.07, FL, 0.16, lamp)                               # the lens, facing out
        # its hood over the top and down the sides
        pb((x, y + side * 0.17, FL + 0.2), (0.44, 0.26, 0.03), "dark")
        for sx in (-1, 1):
            pb((x + sx * 0.21, y + side * 0.14, FL + 0.07), (0.02, 0.2, 0.27), "dark")
        if side < 0:
            oc.marker(lamp, (x, y - 0.07, FL), post)

# ---- the gate's machine beside the mast, on the arm's side, and the relay case behind ---------------
both((PIVOT[0] - 0.02, 0.0, 0.62), (0.36, 0.42, 1.0), "metal")                   # the machine housing
pb((PIVOT[0] - 0.02, 0.0, 1.14), (0.4, 0.46, 0.05), "metal")
pb((PIVOT[0] - 0.2, 0.0, 0.62), (0.01, 0.3, 0.6), "dark")                  # an access door's line
both((0.55, 0.55, 0.65), (0.7, 0.55, 1.3), "case")                                # the relay case, left and behind
post.prism((0.55, 0.55, 1.3, 0.74, 0.6), (0.55, 0.55, 1.4, 0.6, 0.45), m["case"])
pb((0.55, 0.27, 0.7), (0.5, 0.02, 0.9), "dark")
pb((0.32, 0.25, 0.75), (0.04, 0.04, 0.12), "metal")                          # its latch
post.beam((0.3, 0.45, 0.05), (0.08, 0.08, 0.05), 0.08, 0.08, m["dark"])           # conduit to the mast
post.beam((0.08, 0.08, 0.05), (0.08, 0.08, 2.7), 0.05, 0.05, m["dark"])           # and up it to the lights

# ---- the arm: modelled down, level, reaching to -X, origin at the pivot ------------------------------
arm = oc.Part("arm", PIVOT, parent=post)
px, py, pz = PIVOT
tip = px - ARM_LEN
# the arm tapers from 0.16 m deep at the pivot to 0.08 at the tip; bands of red and white
BAND = 0.6
n = math.ceil((ARM_LEN - 0.15) / BAND)                                                # the last band runs to the tip
for k in range(n):
    x0 = px - 0.15 - k * BAND
    x1 = max(x0 - BAND, tip)
    f0, f1 = (px - x0) / ARM_LEN, (px - x1) / ARM_LEN
    h0, h1 = 0.16 - 0.08 * f0, 0.16 - 0.08 * f1
    arm.prism(((x0 + x1) / 2, py, pz - (h0 + h1) / 4, x0 - x1, 0.1), ((x0 + x1) / 2, py, pz + (h0 + h1) / 4, x0 - x1, 0.09), m["red" if k % 2 == 0 else "white"])
arm.box((px - 0.05, py, pz), (0.3, 0.14, 0.22), m["metal"])                        # the clamp on the shaft
arm.box((px + 0.05, py, pz), (0.12, 0.5, 0.12), m["metal"])                        # the shaft through the machine
# the counterweight on the short end
arm.beam((px + 0.1, py + 0.18, pz), (px + 0.95, py + 0.18, pz + 0.12), 0.06, 0.1, m["metal"])
for k in range(3):
    arm.box((px + 0.62 + k * 0.13, py + 0.18, pz + 0.07), (0.11, 0.18, 0.42), m["dark"])
# its lamps: two that flash in turn near the pivot end, one steady at the tip; a white tip guard
for x, lamp in ((px - 1.4, "lamp_a"), (px - 3.6, "lamp_b"), (tip + 0.25, "lamp_tip")):
    top = (0.16 - 0.08 * (px - x) / ARM_LEN) / 2 - 0.01                               # the stem stands in the tapering arm
    arm.box((x, py, pz + (top + 0.165) / 2), (0.08, 0.08, 0.165 - top), m["metal"])
    arm.lathe((x, py), [(pz + 0.16, 0.08), (pz + 0.3, 0.08), (pz + 0.31, 0.0)], 8, m[lamp])
arm.box((tip + 0.02, py, pz), (0.06, 0.12, 0.12), m["white"])

oc.export("oxgate_crossing_gate", [post, solid, arm], notes=(
    "Oxgate crossing signal: mast 4.9 m with a crossbuck, a bell on top, two pairs of flashers facing both ways and a "
    "7.6 m gate arm from a pivot 1.05 m up beside the mast, reaching to Blender -X. Zero at the mast's foot; front to "
    "Blender -Y (the game's +Z). Parts: post, solid-colonly (mast, footing, machine, case), arm (origin at the pivot, "
    "modelled down; +85 degrees about its own Y raises it). Markers: bell, lamp_a, lamp_b. Lamp roles lamp_a/lamp_b "
    "flash in turn; lamp_tip is steady."))
oc.preview("oxgate_crossing_gate", (8.8, 1.2, 5.3), shots=(("front", 20, 10), ("back", 200, 10)), middle=(-3.2, 0, 2.2))
