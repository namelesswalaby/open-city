"""Tolvermill's Wendwater works bus shelter on the edge of the Village Green (START_HERE.md,
item 4). Shift workers wait here for the 05:40, 13:40 and 21:40 works buses. Nothing named
or lettered.

Run with:  python art/build.py mill_works_shelter
Writes mods/base/models/mill_works_shelter.glb and its record to art/data/.

A modest 4.0 x 2.0 m treated-timber post-and-beam shelter on a brushed concrete pad, covered
by a backward-sloping corrugated metal shed roof (sheds rain behind the windbreak rather
than onto boarding passengers, with one fresher replacement galvanized sheet). Full-width
rear timber shiplap windbreak, partial 1.26 m side windscreens with waist-high boarding and
framed upper sightline glazing so seated and standing workers can spot an approaching bus
along Main Street without stepping into the rain, and a wide unobstructed 3.82 m open street
front. Includes a simple unlettered timetable case and a caged overhead bulkhead light on a
timer box. Intentionally omits a baked bench: the west bay reserves clear space for Open
City's 1.70 x 0.88 x 0.59 m interactive bench while the east bay provides clear covered
standing room for several workers.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the open street front
to +z. Zero on the ground at pad threshold level, in the middle of the 4.0 x 2.0 m frame.

Roles: "timber", "boards", "board_line", "patch", "stain", "trim", "roof", "galv", "glass",
"concrete", "footing", "iron", "paper", "lamp".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "timber": "#6a5138",
    "boards": "#cfc5ad",
    "board_line": "#afa48c",
    "patch": "#dfd3b6",
    "stain": "#867e6d",
    "trim": "#476253",
    "roof": "#52585a",
    "galv": "#8d9598",
    "glass": "#283439",
    "concrete": "#9a958a",
    "footing": "#787368",
    "iron": "#36393b",
    "paper": "#e8e3d5",
    "lamp": "#f0ead8",
}

oc.reset()
SHINY = ("glass", "roof", "galv", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_works_shelter")

WX, WZ = 4.0, 2.0                   # nominal timber frame width (x) and depth (z)
PX = 1.98                           # outer post centres: x = -1.98, +1.98 (3.82 m clear opening)
PZ_BACK, PZ_FRONT = -0.96, 0.96     # rear & front post centres
SIDE_Z1 = 0.30                      # partial side screens run z = -0.96 .. +0.30 (front 0.66 m open)

# Reserved interactive bench placement (NOT baked into mesh or collision):
# Bench dimensions: 1.70 m wide, 0.88 m high, 0.59 m deep, 0.45 m seat height.
BENCH_POS = (-0.90, 0.00, -0.54)    # base centre on y = 0 pad; faces +z (yaw 0 deg)
BENCH_FACING = (0.0, 0.0, 1.0)
BENCH_SIZE = (1.70, 0.88, 0.59)
LIGHTS = ((0.00, 2.28, -0.05),)     # practical caged overhead bulkhead light

# --- 1. Single non-overlapping concrete pad footing (top flush at y = 0.00 threshold).
PAD_W, PAD_D = WX + 0.36, WZ + 0.36 # 4.36 x 2.36 m pad
b.box((0.0, -0.60, 0.0), (PAD_W, 1.20, PAD_D), m["footing"], solid=True,
      faces={"top": m["concrete"]})
b.box((0.0, 0.002, 0.0), (0.016, 0.004, PAD_D - 0.12), m["footing"])  # central slab expansion joint

# --- 2. Non-overlapping simplified collision volumes (solid-colonly: 7 disjoint convex parts).
# Rear windbreak wall collider: x in [-2.05, +2.05], y in [0.00, 2.17], z in [-1.03, -0.89].
b.hit((0.0, 1.085, PZ_BACK), (4.10, 2.17, 0.14))
# Partial side screen colliders: x in [+-1.91..+-2.05], y in [0.00, 2.21], z in [-0.89, +0.37].
for sx in (-1, 1):
    b.hit((sx * PX, 1.105, (-0.89 + 0.37) / 2), (0.14, 2.21, 0.37 - (-0.89)))
    # Front corner post colliders: x in [+-1.91..+-2.05], y in [0.00, 2.45], z in [+0.89, +1.03].
    b.hit((sx * PX, 1.225, PZ_FRONT), (0.14, 2.45, 0.14))

# --- 3. Timber post-and-beam frame with galvanized steel base shoes (employer rot-proofing).
ROOF_X = 2.20                       # 4.40 m roof width (0.15 m side overhang past posts)
ROOF_Z = 1.20                       # 2.40 m roof depth (0.17 m front/rear overhang past posts)
Y_FRONT_U = 2.54                    # roof deck underside at z = +1.20 (front high edge)
Y_BACK_U = 2.18                     # roof deck underside at z = -1.20 (rear drip edge)
ROOF_THICK = 0.05


def roof_under_y(z_val):
    return Y_BACK_U + (Y_FRONT_U - Y_BACK_U) * (z_val - (-ROOF_Z)) / (2 * ROOF_Z)


# Posts: two front corners, three rear posts (middle post stiffens the 4 m windbreak), two side mullions.
POSTS = [
    (-PX, PZ_FRONT, 0.14),
    (PX, PZ_FRONT, 0.14),
    (-PX, PZ_BACK, 0.14),
    (0.0, PZ_BACK, 0.12),
    (PX, PZ_BACK, 0.14),
    (-PX, SIDE_Z1, 0.11),
    (PX, SIDE_Z1, 0.11),
]
for px, pz, pw in POSTS:
    top_y = roof_under_y(pz) - 0.02
    b.box((px, 0.08, pz), (pw + 0.024, 0.16, pw + 0.024), m["galv"])  # bolted steel post shoe
    b.box((px, (0.16 + top_y) / 2, pz), (pw, top_y - 0.16, pw), m["timber"])

# Front header beam (clear underside at y = 2.35 m across full 3.82 m front opening) & rear wall plate.
Y_F_BEAM = roof_under_y(PZ_FRONT) - 0.09
Y_B_BEAM = roof_under_y(PZ_BACK) - 0.08
b.box((0.0, Y_F_BEAM, PZ_FRONT), (2 * PX + 0.14, 0.13, 0.12), m["timber"])
b.box((0.0, Y_B_BEAM, PZ_BACK), (2 * PX + 0.14, 0.12, 0.12), m["timber"])

# Side top tie beams & short upper knee braces (kept above y = 1.98 m, clear of all walk/sight zones).
for sx in (-1, 1):
    b.beam((sx * PX, Y_B_BEAM, PZ_BACK), (sx * PX, Y_F_BEAM, PZ_FRONT), 0.11, 0.11, m["timber"])
    # Front-plane corner knee braces stiffening the open street portal.
    b.beam((sx * (PX - 0.05), 1.98, PZ_FRONT),
           (sx * (PX - 0.42), Y_F_BEAM - 0.04, PZ_FRONT), 0.07, 0.07, m["timber"])
    # Side-plane knee braces at front posts.
    b.beam((sx * PX, 1.98, PZ_FRONT - 0.05),
           (sx * PX, Y_F_BEAM - 0.04, PZ_FRONT - 0.40), 0.07, 0.07, m["timber"])

# Four sloped timber rafters under the roof deck.
for rx in (-PX, -0.66, 0.66, PX):
    b.beam((rx, roof_under_y(-ROOF_Z + 0.05) - 0.035, -ROOF_Z + 0.05),
           (rx, roof_under_y(ROOF_Z - 0.05) - 0.035, ROOF_Z - 0.05), 0.07, 0.07, m["timber"])

# --- 4. Rear timber windbreak (z = -0.96) with damp kick-board, shiplap & one repaired plank.
# Spans between outer posts in two bays: west (-1.91.. -0.06) and east (+0.06.. +1.91).
for bx0, bx1 in ((-PX + 0.07, -0.06), (0.06, PX - 0.07)):
    bw = bx1 - bx0
    bxm = (bx0 + bx1) / 2
    b.box((bxm, 0.12, PZ_BACK), (bw, 0.24, 0.06), m["stain"])         # splash-stained base kick-plank
    b.box((bxm, (0.24 + Y_B_BEAM - 0.06) / 2, PZ_BACK),
          (bw, (Y_B_BEAM - 0.06) - 0.24, 0.055), m["boards"])
    for i in range(1, 8):
        ly = 0.24 + i * 0.23
        if ly < Y_B_BEAM - 0.10:
            b.box((bxm, ly, PZ_BACK + 0.030), (bw, 0.016, 0.008), m["board_line"])
            b.box((bxm, ly, PZ_BACK - 0.030), (bw, 0.016, 0.008), m["board_line"])

# Mismatched newer replacement plank on lower east rear bay + interior backrest rub-rail on west bay.
b.box((0.985, 0.585, PZ_BACK), (1.85, 0.22, 0.060), m["patch"])
b.box((-0.985, 0.84, PZ_BACK + 0.04), (1.80, 0.11, 0.022), m["trim"]) # wall guard rail behind bench bay

# --- 5. Partial side protection with upper sightline windows (z = -0.89 .. +0.245).
SW_Z0, SW_Z1 = PZ_BACK + 0.07, SIDE_Z1 - 0.055
SW_LEN = SW_Z1 - SW_Z0
SW_ZM = (SW_Z0 + SW_Z1) / 2

for sx in (-1, 1):
    wx = sx * PX
    # Waist-high windbreak boarding (y = 0.00 .. 1.02 m, shields seated workers cleanly).
    b.box((wx, 0.12, SW_ZM), (0.055, 0.24, SW_LEN), m["stain"])
    b.box((wx, 0.62, SW_ZM), (0.055, 0.76, SW_LEN), m["boards"])
    for ly in (0.47, 0.70, 0.93):
        b.box((wx + sx * 0.030, ly, SW_ZM), (0.008, 0.016, SW_LEN), m["board_line"])
        b.box((wx - sx * 0.030, ly, SW_ZM), (0.008, 0.016, SW_LEN), m["board_line"])
    # Framed upper sightline window (y = 1.04 .. 2.04 m) for clear view of approaching works bus.
    b.box((wx, 1.03, SW_ZM), (0.11, 0.06, SW_LEN + 0.02), m["trim"])  # sill cap
    b.box((wx, 2.05, SW_ZM), (0.10, 0.06, SW_LEN + 0.02), m["trim"])  # head rail
    b.box((wx, 1.54, SW_ZM), (0.024, 0.96, SW_LEN - 0.04), m["glass"])
    b.box((wx, 1.54, SW_ZM), (0.055, 0.96, 0.045), m["trim"])         # central glazing mullion

# --- 6. Corrugated metal shed roof (sloping -z), replacement galvanized panel & rear gutter.
b.slab(
    [(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
    Y_BACK_U, Y_FRONT_U + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_FRONT_U, Y_FRONT_U, Y_BACK_U, Y_BACK_U],
    top_y=[Y_FRONT_U + ROOF_THICK, Y_FRONT_U + ROOF_THICK,
           Y_BACK_U + ROOF_THICK, Y_BACK_U + ROOF_THICK],
)
# Mismatched newer galvanized replacement sheet on the east-rear roof section (x: +0.72..+1.84).
GY_F = roof_under_y(0.20) + ROOF_THICK + 0.004
GY_B = Y_BACK_U + ROOF_THICK + 0.004
b.slab(
    [(0.72, 0.20), (1.84, 0.20), (1.84, -ROOF_Z), (0.72, -ROOF_Z)],
    GY_B, GY_F + 0.010, m["galv"],
    bottom_y=[GY_F, GY_F, GY_B, GY_B],
    top_y=[GY_F + 0.010, GY_F + 0.010, GY_B + 0.010, GY_B + 0.010],
)
# Economical corrugated standing ribs down the roof slope + green timber fascia boards.
for i in range(15):
    rx = -1.96 + i * 0.28
    rib_mat = m["galv"] if 0.70 <= rx <= 1.86 else m["roof"]
    b.beam((rx, Y_BACK_U + ROOF_THICK + 0.016, -ROOF_Z - 0.01),
           (rx, Y_FRONT_U + ROOF_THICK + 0.016, ROOF_Z + 0.01), 0.055, 0.024, rib_mat)

b.box((0.0, Y_FRONT_U + 0.02, ROOF_Z - 0.02), (2 * ROOF_X, 0.08, 0.04), m["trim"])
for sx in (-1, 1):
    b.beam((sx * (ROOF_X - 0.02), Y_BACK_U + 0.02, -ROOF_Z),
           (sx * (ROOF_X - 0.02), Y_FRONT_U + 0.02, ROOF_Z), 0.04, 0.08, m["trim"])

# Rear galvanized eaves gutter & west-corner rainwater downpipe.
b.box((0.0, Y_BACK_U - 0.01, -ROOF_Z - 0.045), (2 * ROOF_X - 0.04, 0.07, 0.08), m["galv"])
b.box((-PX - 0.07, 1.08, -ROOF_Z + 0.14), (0.06, 2.12, 0.06), m["galv"])
b.beam((-PX - 0.07, Y_BACK_U - 0.02, -ROOF_Z - 0.03),
       (-PX - 0.07, 2.12, -ROOF_Z + 0.14), 0.06, 0.06, m["galv"])

# --- 7. Simple timetable mounting panel (in +x standing bay) & practical overhead bulkhead light.
TT_X, TT_Y, TT_Z = 1.02, 1.44, PZ_BACK + 0.045
b.box((TT_X, TT_Y, TT_Z), (0.62, 0.76, 0.030), m["trim"])             # painted timber backboard
b.box((TT_X, TT_Y, TT_Z + 0.020), (0.52, 0.66, 0.012), m["galv"])     # weatherproof metal frame
b.box((TT_X, TT_Y, TT_Z + 0.028), (0.44, 0.58, 0.006), m["paper"])    # unlettered schedule sheet
for ry in (1.58, 1.44, 1.30):                                         # 3 shift blocks (05:40/13:40/21:40)
    b.box((TT_X, ry, TT_Z + 0.032), (0.36, 0.07, 0.004), m["concrete"])
b.box((TT_X, TT_Y, TT_Z + 0.036), (0.46, 0.60, 0.004), m["glass"])    # protective perspex cover

# Weatherproof timer switch box on centre rear post + steel conduit to caged overhead bulkhead light.
LX, LY, LZ = LIGHTS[0]
b.box((0.0, 1.72, PZ_BACK + 0.075), (0.14, 0.18, 0.06), m["galv"])
b.box((0.0, 2.00, PZ_BACK + 0.068), (0.025, 0.40, 0.025), m["galv"])
b.beam((0.0, roof_under_y(PZ_BACK + 0.08) - 0.02, PZ_BACK + 0.08),
       (LX, roof_under_y(LZ) - 0.02, LZ), 0.025, 0.025, m["galv"])
b.box((LX, LY + 0.06, LZ), (0.86, 0.06, 0.16), m["iron"])             # cast-metal batten housing
b.box((LX, LY + 0.01, LZ), (0.78, 0.05, 0.12), m["lamp"])             # practical diffuser lens
for gx in (-0.30, -0.10, 0.10, 0.30):
    b.box((gx, LY - 0.018, LZ), (0.018, 0.014, 0.14), m["iron"])      # wire guard ribs

b.done(
    "Tolvermill works bus shelter: 4.0 x 2.0 m timber post-and-beam shelter on a 4.36 x 2.36 m "
    "concrete pad, backward-sloping corrugated metal roof (with replacement galvanized panel), "
    "rear timber windbreak, partial side windscreens with upper sightline windows, unlettered "
    "timetable case and overhead caged bulkhead light. No baked bench: west bay reserves clear "
    "space for Open City's 1.70 x 0.88 x 0.59 m interactive bench at (-0.90, 0.00, -0.54) facing "
    "+z; east bay provides clear covered standing room. Zero at pad centre threshold; front to +z. "
    "Solid shape: 'solid-colonly'.",
    shots=(("front", 28, 14), ("back", 208, 14)),
)
