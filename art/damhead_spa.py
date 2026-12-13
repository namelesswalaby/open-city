"""Damhead upscale hillside thermal spa (12.0 x 10.0 m pale limestone & slatted-cedar
pavilion on a 1.50 m foundation skirt; pc-gemini-studio-003 Damhead 7/8). Features a
soaring upward-sloping monopitch roof facing the reservoir (+Z), vertical cedar privacy
screens, rear arrival reception & robe counter, walk-in cedar sauna room, and a bright
reservoir-view relaxation hall with a stone-coped thermal soaking basin.

Run with:  python art/build.py damhead_spa

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1368 total (900 seen, 468 solid-colonly); GLB 83356 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [12.44, 11.495, 6.405] m.
  - previews: front and back Workbench renders inspected; monopitch roof, louvers and doors clean.
  - Wall footprint: 12.00 x 10.00 m (x: -6.00..+6.00, z: -5.00..+5.00) on 1.50 m skirt
    (y: -1.50..0.00 m); monopitch roof rises from 3.30 m (-Z) to 4.65 m (+Z).
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front roof overhang 0.85 m (<= 1.00 m);
    rear arrival canopy 0.65 m.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      REAR_DOOR    centre (+3.20, 0.00, -5.00), 1.44 x 2.30 m, faces -z (street arrival)
      TERRACE_DOOR centre (+2.80, 0.00, +5.00), 1.60 x 2.35 m, faces +z (view terrace)
      SAUNA_DOOR   centre (-2.65, 0.00, -3.15), 1.34 x 2.25 m, faces +x (cedar sauna)
  - Routes (0.70 x 1.80 m player):
      2.40 m+ clear slate path from REAR_DOOR past reception desk into the reservoir-view
      thermal hall, 1.80 m+ perimeter walk around the soaking basin, and direct access to
      SAUNA_DOOR and TERRACE_DOOR.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      SPA_RECEPTION_POS = (+3.20, 0.00, -3.10), facing (0, 0, +1)
      ROBE_COUNTER_POS  = (+3.20, 0.00, -1.00), facing (0, 0, -1)
      SAUNA_BENCH_POS   = (-4.10, 0.00, -3.15), facing (-1, 0, 0)
      BASIN_EDGE_POS    = (+0.20, 0.00, +2.50), facing (-1, 0, 0)
      LOUNGER_A_POS     = (+3.60, 0.00, +2.60), facing (0, 0, +1)  # unbaked lounger reserve
      LOUNGER_B_POS     = (+4.90, 0.00, +2.60), facing (0, 0, +1)  # unbaked lounger reserve
  - LIGHTS:
      (+3.20, 3.25, -3.00), (-0.80, 3.45, -1.40), (-2.20, 3.85, +2.40),
      (+2.80, 3.85, +2.40), (+3.20, 2.55, -5.35)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#b3aca0",      # pale warm honed limestone walls
    "footing": "#666158",     # 1.50 m hillside stone skirt
    "concrete": "#cbc4b8",    # stone basin coping & sills
    "timber": "#9a6c40",      # warm Nordic cedar slats, sauna & soffit
    "roof": "#353c42",        # dark slate-zinc monopitch roof
    "trim": "#2b3134",        # bronze-black glazing frames
    "floor": "#8d8a84",       # non-slip honed slate spa floor
    "glass": "#23363f",       # tall reservoir-view glazing
    "tin_blue": "#3d7a8a",    # calm thermal soaking water surface
    "counter": "#58625c",     # calm sage-stone reception desk
    "tin_green": "#536e5b",   # rolled spa towels & planters
    "lamp": "#f7edd4",        # soft warm spa downlights
}

oc.reset()
SHINY = ("glass", "roof", "trim", "tin_blue", "lamp")
m = {role: oc.mat(role, c, rough=0.25 if role == "tin_blue" else (0.36 if role in SHINY else 0.88))
     for role, c in COLOURS.items()}
b = Build("damhead_spa")

WX, WZ = 12.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.00..+6.00, z: -5.00..+5.00
T = 0.34
EAVES_N = 3.30
EAVES_S = 4.65
SLOPE = (EAVES_S - EAVES_N) / WZ

REAR_DOOR = (3.20, 1.44, 2.30)
TERRACE_DOOR = (2.80, 1.60, 2.35)
SAUNA_DOOR = (-3.15, 1.34, 2.25)

SPA_RECEPTION_POS = (3.20, 0.00, -3.10)
ROBE_COUNTER_POS = (3.20, 0.00, -1.00)
SAUNA_BENCH_POS = (-4.10, 0.00, -3.15)
BASIN_EDGE_POS = (0.20, 0.00, 2.50)
LOUNGER_A_POS = (3.60, 0.00, 2.60)
LOUNGER_B_POS = (4.90, 0.00, 2.60)

LIGHTS = (
    (3.20, 3.25, -3.00),
    (-0.80, 3.45, -1.40),
    (-2.20, 3.85, 2.40),
    (2.80, 3.85, 2.40),
    (3.20, 2.55, -5.35),
)

# --- 1. Continuous 1.50 m foundation skirt & non-slip slate floor.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Limestone Perimeter Walls rising to soaring +Z monopitch facade.
front_gaps = [
    (TERRACE_DOOR[0], TERRACE_DOOR[1], 0.0, TERRACE_DOOR[2]),
    (-2.40, 5.40, 0.50, 3.45),                          # tall panoramic thermal-hall window
    (4.80, 1.40, 0.50, 3.45),
]
back_gaps = [(REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]), (-0.80, 2.20, 1.55, 2.50)]
west_gaps = [(2.40, 2.80, 0.70, 2.95)]
east_gaps = [(2.40, 2.80, 0.70, 2.95)]

b.wall("x", S - T / 2, W, E, EAVES_S, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES_N, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES_N, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES_N, m["siding"], gaps=east_gaps, thick=T)
# Sloped side spandrels filling EAVES_N..EAVES_S under the monopitch roof.
for sx in (-1, 1):
    xm = W + T / 2 if sx == -1 else E - T / 2
    b.slab([(xm - T / 2, S - T), (xm + T / 2, S - T), (xm + T / 2, N + T), (xm - T / 2, N + T)],
           EAVES_N, EAVES_S, m["siding"], solid=True,
           bottom_y=[EAVES_N, EAVES_N, EAVES_N, EAVES_N],
           top_y=[EAVES_S, EAVES_S, EAVES_N + 0.02, EAVES_N + 0.02])

# Vertical cedar privacy screen louvers on the exterior flanks (distinctive Nordic-spa read!).
for lz in (-4.20, -3.40, -2.60, -1.80, -1.00, -0.20):
    b.box((W - 0.05, 1.65, lz), (0.08, 3.10, 0.14), m["timber"])
    b.box((E + 0.05, 1.65, lz), (0.08, 3.10, 0.14), m["timber"])

# Glazing & rear arrival canopy.
b.box((-2.40, 1.975, S - 0.17), (5.40, 2.95, 0.035), m["glass"])
for mx in (-4.20, -2.40, -0.60):
    b.box((mx, 1.975, S - 0.17), (0.06, 2.95, 0.07), m["trim"])
b.box((4.80, 1.975, S - 0.17), (1.40, 2.95, 0.035), m["glass"])
b.box((-0.80, 2.025, N + 0.17), (2.20, 0.95, 0.035), m["glass"])
b.box((W + 0.17, 1.825, 2.40), (0.035, 2.25, 2.80), m["glass"])
b.box((E - 0.17, 1.825, 2.40), (0.035, 2.25, 2.80), m["glass"])
b.box((REAR_DOOR[0] + REAR_DOOR[1] / 2 + 0.44, 1.12, N - 0.045), (0.80, 2.22, 0.045), m["timber"])
b.box((REAR_DOOR[0], 2.52, N - 0.32), (2.10, 0.12, 0.65), m["roof"], solid=True)

# --- 3. Soaring Monopitch Slate-Zinc Roof (side overhang 0.22 m, front overhang 0.85 m).
RX = WX / 2 + 0.22
RZ_N, RZ_S = N - 0.24, S + 0.85
YN = EAVES_N - SLOPE * 0.24
YS = EAVES_S + SLOPE * 0.85
R_THICK = 0.14
b.slab([(-RX, RZ_S), (RX, RZ_S), (RX, RZ_N), (-RX, RZ_N)],
       YN, YS + R_THICK, m["roof"], solid=True,
       bottom_y=[YS, YS, YN, YN], top_y=[YS + R_THICK, YS + R_THICK, YN + R_THICK, YN + R_THICK])

# --- 4. Interior: Cedar Sauna Room, Reception/Robe Desk & Stone-Coped Thermal Basin.
# A) Cedar sauna enclosure in rear-west corner (x: -5.66..-2.65, z: -4.66..-1.70, open SAUNA_DOOR).
b.wall("z", -2.65, -4.66, -1.70, 2.75, m["timber"],
       gaps=[(SAUNA_DOOR[0], SAUNA_DOOR[1], 0.0, SAUNA_DOOR[2])], thick=0.14)
b.wall("x", -1.70, -5.66, -2.65, 2.75, m["timber"], gaps=[(-4.15, 1.40, 1.10, 2.25)], thick=0.14)
b.box((-4.15, 1.675, -1.70), (1.40, 1.15, 0.03), m["glass"])
b.box((-4.15, 2.80, -3.18), (3.00, 0.12, 2.96), m["timber"], solid=True)
# Tiered cedar sauna benches along west wall inside sauna (leaving 1.65 m clear inside).
b.box((-5.22, 0.45, -3.18), (0.68, 0.10, 2.60), m["timber"])
b.box((-4.72, 0.22, -3.18), (0.36, 0.10, 2.60), m["timber"])
b.hit((-5.04, 0.30, -3.18), (1.04, 0.60, 2.64))

# B) Reception & robe counter (x: +1.60..+4.60, z: -2.15..-1.55).
b.box((3.10, 0.46, -1.85), (2.96, 0.92, 0.56), m["counter"])
b.box((3.10, 0.94, -1.85), (3.02, 0.05, 0.62), m["timber"])
b.box((4.05, 1.04, -1.85), (0.56, 0.16, 0.36), m["tin_green"])      # folded spa towels
b.hit((3.10, 0.48, -1.85), (3.02, 0.96, 0.62))

# C) Stone-coped shallow thermal soaking basin (x: -4.10..-0.60, z: +1.15..+3.75; 1.80 m+ walk around).
b.box((-2.35, 0.19, 2.45), (3.50, 0.38, 2.60), m["concrete"], solid=True)
b.box((-2.35, 0.385, 2.45), (2.96, 0.02, 2.06), m["tin_blue"])      # calm thermal water surface

# --- 5. Practical spa downlights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.22, 0.04, 0.22), m["trim"])
    b.box((lx, ly, lz), (0.14, 0.04, 0.14), m["lamp"])

b.done(
    "Damhead hillside thermal spa: 12.0 x 10.0 m pale limestone and vertical slatted-cedar "
    "pavilion on a 1.50 m skirt with soaring monopitch roof toward the reservoir (+Z), "
    "1.44 x 2.30 m rear arrival door, reception/robe counter, walk-in cedar sauna room "
    "(1.34 x 2.25 m door), stone-coped thermal soaking basin, and 1.60 x 2.35 m reservoir "
    "terrace door. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
