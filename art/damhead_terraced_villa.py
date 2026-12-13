"""Damhead hillside villa. Build with python art/build.py damhead_terraced_villa.
Street door at (3.20, -4.50), terrace slider at (-0.80, 3.00), garden at (3.40, 4.50).
The ground floor is open. The setback upper storey is closed.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#9a9386",      # dressed pale Damhead upland ashlar stone
    "footing": "#6b655a",     # 1.50 m hillside rubble foundation skirt
    "concrete": "#bfb8aa",    # dressed gritstone copings, lintels & sills
    "seam": "#7a7367",        # hearth stone & terrace parapet plinth
    "timber": "#8c633e",      # warm oiled cedar soffits, upper cladding & island
    "roof": "#3a4148",        # dark Welsh slate low-pitch roofs
    "trim": "#2f3538",        # bronze-dark aluminum glazing mullions & frames
    "glass": "#24353e",       # wide reservoir-view glazing & terrace guard
    "floor": "#a8a194",       # honed limestone interior & loggia floor
    "counter": "#4a5352",     # stone kitchen island base
    "fabric": "#516f71",
    "dark": "#1c1c1c",        # fireplace firebox recess
    "lamp": "#f6ecd2",        # warm architectural downlights
}

oc.reset()
SHINY = ("glass", "roof", "trim", "lamp")
m = {role: oc.mat(role, c, rough=0.35 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_terraced_villa")

WX, WZ = 11.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -4.50..+4.50
T = 0.34
GF = 3.15
LOGGIA_Z = 3.00                                         # enclosed front wall recessed 1.50 m

REAR_DOOR = (3.20, 1.44, 2.30)
LOGGIA_DOOR = (-0.80, 2.20, 2.35)
TERRACE_EXIT = (3.40, 1.50, 2.35)

LIGHTS = (
    (-2.60, 2.96, 0.40),
    (1.40, 2.96, 0.40),
    (2.80, 2.96, -2.20),
    (-0.80, 2.96, 3.75),
    (3.20, 2.55, -4.80),
)

# --- 1. Continuous 1.50 m hillside stone foundation skirt & honed limestone floor.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, -0.05, S + 0.08), (WX + 0.24, 0.10, 0.12), m["concrete"])

# --- 2. Ground-Floor Walls (enclosed z: -4.50..+3.00; covered front loggia z: +3.00..+4.50).
rear_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-2.40, 2.20, 1.15, 2.35)]
loggia_wall_gaps = [
    (LOGGIA_DOOR[0], LOGGIA_DOOR[1], 0.0, LOGGIA_DOOR[2]),
    (-3.75, 1.90, 0.50, 2.35),
    (2.85, 2.60, 0.50, 2.35),
]
west_gaps = [(0.40, 1.40, 0.85, 2.35)]
east_gaps = [(-0.80, 1.80, 0.90, 2.35)]

b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=rear_gaps, thick=T)
b.wall("x", LOGGIA_Z - T / 2, W, E, GF, m["siding"], gaps=loggia_wall_gaps, thick=T)
b.wall("z", W + T / 2, N + T, LOGGIA_Z - T, GF, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, LOGGIA_Z - T, GF, m["siding"], gaps=east_gaps, thick=T)

# Ground-floor slab ceiling / upper terrace deck (extends over the entire 11 x 9 m loggia!).
b.box((0.0, GF + 0.12, 0.0), (WX + 0.44, 0.24, WZ + 0.60), m["concrete"], solid=True,
      faces={"bottom": m["timber"], "top": m["floor"]})

# Loggia slender steel/stone columns & low reservoir-view balustrade (open at TERRACE_EXIT!).
for px in (-5.32, -1.80, 1.80, 5.32):
    b.box((px, GF / 2, S - 0.14), (0.24, GF, 0.24), m["siding"], solid=True)
# Low front stone parapet + glass rail from x=-5.20..+2.65 and x=+4.15..+5.20 (1.50 m open gap!).
b.box((-1.28, 0.28, S - 0.14), (7.84, 0.56, 0.20), m["seam"], solid=True)
b.box((-1.28, 0.78, S - 0.14), (7.80, 0.44, 0.04), m["glass"])
b.box((-1.28, 1.02, S - 0.14), (7.84, 0.05, 0.08), m["trim"])
b.box((4.68, 0.28, S - 0.14), (1.04, 0.56, 0.20), m["seam"], solid=True)
b.box((4.68, 0.78, S - 0.14), (1.00, 0.44, 0.04), m["glass"])
# Side loggia balustrades closing x = W and x = E along z: +3.00..+4.36.
for sx in (-1, 1):
    b.box((sx * (E - 0.14), 0.28, 3.68), (0.20, 0.56, 1.36), m["seam"], solid=True)
    b.box((sx * (E - 0.14), 0.78, 3.68), (0.04, 0.44, 1.32), m["glass"])

# Glazing in ground-floor windows (no glass across LOGGIA_DOOR or REAR_DOOR).
for gx, gw in ((-3.75, 1.90), (2.85, 2.60)):
    b.box((gx, 1.425, LOGGIA_Z - 0.17), (gw, 1.85, 0.035), m["glass"])
    b.box((gx, 1.425, LOGGIA_Z - 0.17), (0.05, 1.85, 0.06), m["trim"])
b.box((-2.40, 1.75, N + 0.17), (2.20, 1.20, 0.035), m["glass"])
b.box((W + 0.17, 1.60, 0.40), (0.035, 1.50, 1.40), m["glass"])
b.box((E - 0.17, 1.625, -0.80), (0.035, 1.45, 1.80), m["glass"])
# Open rear door leaf parked east & canopy hood.
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.44, 1.12, N - 0.045), (0.82, 2.22, 0.045), m["timber"])
b.box((REAR_DOOR[0], 2.52, N - 0.35), (1.90, 0.10, 0.70), m["concrete"], solid=True)

# --- 3. Setback Upper Master Storey (closed box, cedar + stone, x: -3.80..+3.40, z: -4.20..+0.80).
UX0, UX1, UZ0, UZ1 = -3.80, 3.40, -4.20, 0.80
UXM, UZM = (UX0 + UX1) / 2, (UZ0 + UZ1) / 2
UW, UD, UH = UX1 - UX0, UZ1 - UZ0, 2.65
b.box((UXM, GF + 0.24 + UH / 2, UZM), (UW, UH, UD), m["timber"], solid=True)
# Wide panoramic dark-glazed reservoir window band on upper +Z elevation.
b.box((UXM, GF + 0.24 + 1.40, UZ1 + 0.02), (UW - 0.90, 1.60, 0.04), m["glass"])
for mx in (-2.00, 0.00, 2.00):
    b.box((UXM + mx, GF + 0.24 + 1.40, UZ1 + 0.03), (0.07, 1.64, 0.06), m["trim"])
# Upper low-pitched slate roof with crisp overhanging eaves.
UY0 = GF + 0.24 + UH
b.slab([(UX0 - 0.24, UZ1 + 0.35), (UX1 + 0.24, UZ1 + 0.35),
        (UX1 + 0.24, UZ0 - 0.28), (UX0 - 0.24, UZ0 - 0.28)],
       UY0, UY0 + 0.65, m["roof"], solid=True,
       bottom_y=[UY0 + 0.42, UY0 + 0.42, UY0, UY0],
       top_y=[UY0 + 0.56, UY0 + 0.56, UY0 + 0.14, UY0 + 0.14])
# Upper roof terrace glass balustrade along south edge of ground roof (z = +4.35).
b.box((0.0, GF + 0.78, S - 0.14), (WX - 0.20, 0.95, 0.04), m["glass"])
b.box((0.0, GF + 1.26, S - 0.14), (WX - 0.16, 0.05, 0.07), m["trim"])
# Stone chimney rising cleanly from west hearth past upper roof.
b.box((-4.95, 3.25, -1.65), (0.72, 6.50, 1.10), m["seam"], solid=True)

# --- 4. Interior: West Stone Hearth & East Kitchen Island (all seating unbaked).
# A) West hearth bench & firebox (x: -5.16..-4.48, z: -2.40..-0.90).
b.box((-4.82, 1.55, -1.65), (0.64, 3.10, 1.44), m["seam"])
b.box((-4.52, 0.56, -1.65), (0.12, 0.72, 0.88), m["dark"])
b.box((-4.66, 0.18, -1.65), (0.94, 0.36, 1.66), m["concrete"])
b.hit((-4.72, 1.55, -1.65), (0.86, 3.10, 1.68))

# Offset the island from the arrival door. Keep a clear path through to the loggia.
b.box((0.75, 0.44, -1.88), (2.40, 0.88, 0.76), m["counter"])
b.box((0.75, 0.90, -1.88), (2.46, 0.05, 0.82), m["concrete"])
b.hit((0.75, 0.46, -1.88), (2.46, 0.92, 0.82))
b.box((-0.20, 0.45, -3.86), (2.60, 0.90, 0.62), m["timber"])
b.box((-0.20, 0.92, -3.86), (2.64, 0.05, 0.66), m["concrete"])
b.hit((-0.20, 0.47, -3.86), (2.64, 0.94, 0.66))

# Low built-in window seat beside the hearth, facing the lake.
b.box((-3.20, 0.16, -0.05), (2.36, 0.32, 0.85), m["timber"])
b.box((-3.20, 0.60, -0.40), (2.36, 0.58, 0.18), m["fabric"])
for x in (-3.98, -3.20, -2.42):
    b.box((x, 0.41, 0.04), (0.76, 0.18, 0.72), m["fabric"])
b.hit((-3.20, 0.44, -0.05), (2.36, 0.88, 0.90))

# --- 5. Practical architectural lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.24, 0.05, 0.24), m["trim"])
    b.box((lx, ly, lz), (0.16, 0.04, 0.16), m["lamp"])

b.done(
    "Damhead terraced hillside villa: 11.0 x 9.0 m dressed stone and oiled cedar residence on "
    "a 1.50 m hillside foundation skirt, setback closed upper master storey with panoramic "
    "reservoir window and upper roof terrace, covered front loggia (+Z) with 2.20 x 2.35 m "
    "open slider and 1.50 m terrace exit, 1.44 x 2.30 m rear arrival door, stone hearth, and "
    "kitchen island. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
