"""Regional farm milk collection & creamery depot (11.0 x 10.0 m white-tiled creamery
plant with twin vertical stainless milk silos; pc-gemini-studio-003 Quarry & Farm 6/6).
Distinct from a farm milking shed: features twin 6.40 m vertical stainless raw-milk silos
linked by overhead transfer pipes, a 3.20 x 3.40 m tanker transfer bay under a 1.80 m
working canopy, front quality-lab/dispatch door, interior stainless pasteurizer vats,
and rear crate dispatch bay.

Run with:  python art/build.py farm_milk_depot

Verification status:
  - Pending Blender build.
  - Wall footprint: 11.00 x 10.00 m overall pad (main creamery hall x: -2.40..+5.50,
    z: -5.00..+5.00; west silo & tanker intake apron x: -5.50..-2.40), level floor y=0.00 m.
  - Overhangs: side eaves 0.20 m (<= 0.25 m); front working tanker-transfer canopy projects
    1.80 m (z: +5.00..+6.80, clear head height 3.65 m); twin silos rise to y=6.45 m.
  - Doors & bays (open in seen & solid-colonly, flush thresholds at y=0.00 m):
      TANKER_BAY centre (-0.10, 0.00, +5.00), 3.20 x 3.40 m, faces +z (tanker intake bay)
      LAB_DOOR   centre (+3.60, 0.00, +5.00), 1.44 x 2.30 m, faces +z (dispatch & lab door)
      REAR_BAY   centre (+0.40, 0.00, -5.00), 2.40 x 2.80 m, faces -z (crate dispatch bay)
  - Routes (0.70 x 1.80 m player):
      2.60 m+ straight sanitary concrete aisle from TANKER_BAY past stainless vats to
      REAR_BAY; 2.10 m+ open flow from LAB_DOOR past quality-test bench and control panel.
  - Reserved interaction positions (all >= 0.90 m apart):
      TANKER_MANIFOLD_POS = (-1.10, 0.00, +3.20), facing (-1, 0, 0)
      LAB_BENCH_POS       = (+3.60, 0.00, +1.80), facing (+1, 0, 0)
      PASTEURIZER_POS     = (+1.60, 0.00, -1.40), facing (-1, 0, 0)
      SILO_VALVE_EXT_POS  = (-3.95, 0.00, +1.40), facing (0, 0, -1)
  - LIGHTS:
      (-0.10, 3.85, +2.00), (+3.40, 3.85, +2.00), (+0.60, 3.85, -2.00),
      (+3.40, 3.85, -2.00), (-0.10, 3.58, +5.90), (+3.60, 3.58, +5.90)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#e6e8e8",      # hygienic white creamery insulated panels
    "trim": "#3a789c",        # dairy sky-blue fascia band & doors
    "steel": "#c8d0d4",       # gleaming vertical stainless milk silos & vats
    "galv": "#96a0a6",        # overhead milk transfer pipes & shutter boxes
    "footing": "#66686a",     # heavy concrete plant pad
    "concrete": "#b4b6b4",    # sanitary concrete floor & silo pad
    "roof": "#49525a",        # flat industrial creamery roof
    "iron": "#292c30",        # canopy steel posts & hose manifold
    "tin_blue": "#4689b0",    # blue plastic milk crates
    "glass": "#233842",       # lab & high clerestory windows
    "lamp": "#f7f3e4",        # bright sanitary plant strip lights
}

oc.reset()
SHINY = ("siding", "trim", "steel", "galv", "roof", "iron", "glass", "lamp")
m = {role: oc.mat(role, c, rough=0.28 if role == "steel" else (0.36 if role in SHINY else 0.88))
     for role, c in COLOURS.items()}
b = Build("farm_milk_depot")

WX, WZ = 11.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -5.50..+5.50, z: -5.00..+5.00
HXW = -2.40                                             # main hall x:-2.40..+5.50; west silo pad -5.50..-2.40
T = 0.28
GF = 4.25

TANKER_BAY = (-0.10, 3.20, 3.40)
LAB_DOOR = (3.60, 1.44, 2.30)
REAR_BAY = (0.40, 2.40, 2.80)

TANKER_MANIFOLD_POS = (-1.10, 0.00, 3.20)
LAB_BENCH_POS = (3.60, 0.00, 1.80)
PASTEURIZER_POS = (1.60, 0.00, -1.40)
SILO_VALVE_EXT_POS = (-3.95, 0.00, 1.40)

LIGHTS = (
    (-0.10, 3.85, 2.00),
    (3.40, 3.85, 2.00),
    (0.60, 3.85, -2.00),
    (3.40, 3.85, -2.00),
    (-0.10, 3.58, 5.90),
    (3.60, 3.58, 5.90),
)

# --- 1. Concrete plant pad, west silo pad & front tanker apron.
b.box((0.0, -0.14, 0.0), (WX + 0.14, 0.28, WZ + 0.14), m["footing"], solid=True,
      faces={"top": m["concrete"]})
b.box(((HXW + E) / 2, -0.14, S + 0.90), (E - HXW, 0.28, 1.80), m["footing"], solid=True,
      faces={"top": m["concrete"]})

# --- 2. Main Creamery Plant Walls (x: -2.40..+5.50, y: 0..4.25 m) with Dairy-Blue Fascia.
front_gaps = [
    (TANKER_BAY[0], TANKER_BAY[1], 0.0, TANKER_BAY[2]),
    (LAB_DOOR[0], LAB_DOOR[1], 0.0, LAB_DOOR[2]),
]
back_gaps = [(REAR_BAY[0], REAR_BAY[1], 0.0, REAR_BAY[2]), (3.40, 1.80, 1.60, 2.75)]
east_gaps = [(2.00, 2.20, 1.15, 2.40), (-2.00, 2.20, 1.90, 2.95)]
west_gaps = [(2.60, 1.80, 2.10, 3.05)]

b.wall("x", S - T / 2, HXW, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, HXW, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", HXW + T / 2, N + T, S - T, GF, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=east_gaps, thick=T)

# Flat creamery roof parapet with sky-blue horizontal dairy band + 1.80 m front tanker canopy!
H_CX, H_W = (HXW + E) / 2, E - HXW
b.box((H_CX, GF + 0.18, 0.0), (H_W + 0.40, 0.36, WZ + 0.40), m["roof"], solid=True)
b.box((H_CX, GF + 0.18, S + 0.215), (H_W + 0.42, 0.22, 0.03), m["trim"])
b.box((E + 0.215, GF + 0.18, 0.0), (0.03, 0.22, WZ + 0.42), m["trim"])
b.box((HXW - 0.215, GF + 0.18, 0.0), (0.03, 0.22, WZ + 0.42), m["trim"])
# Working tanker transfer canopy (projects 1.80 m, clear height 3.65 m).
b.box((H_CX, 3.78, S + 0.90), (H_W + 0.20, 0.26, 1.80), m["siding"], solid=True,
      faces={"top": m["roof"]})
b.box((H_CX, 3.78, S + 1.815), (H_W + 0.22, 0.12, 0.03), m["trim"])
for px in (HXW + 0.14, E - 0.14):
    b.box((px, 1.825, S + 1.66), (0.16, 3.65, 0.16), m["iron"], solid=True)

# Glazing, shutter boxes & open blue lab door leaf.
b.box((E - 0.14, 1.775, 2.00), (0.03, 1.25, 2.20), m["glass"])
b.box((E - 0.14, 2.425, -2.00), (0.03, 1.05, 2.20), m["glass"])
b.box((HXW + 0.14, 2.575, 2.60), (0.03, 0.95, 1.80), m["glass"])
b.box((3.40, 2.175, N + 0.14), (1.80, 1.15, 0.03), m["glass"])
b.box((TANKER_BAY[0], 3.52, S + 0.12), (TANKER_BAY[1] + 0.30, 0.26, 0.24), m["galv"])
b.box((REAR_BAY[0], 2.98, N - 0.12), (REAR_BAY[1] + 0.30, 0.30, 0.24), m["galv"])
b.box((LAB_DOOR[0] + LAB_DOOR[1] / 2 + 0.44, 1.13, S + 0.045), (0.80, 2.24, 0.045), m["trim"])

# --- 3. Iconic Twin Vertical Stainless-Steel Raw-Milk Silos on West Pad (x = -3.95)!
for sz in (-2.60, 0.10):
    b.seen.lathe((-3.95, -sz), [(0.0, 1.18), (5.85, 1.18), (6.35, 0.72), (6.45, 0.0)], 14, m["steel"])
    b.hit((-3.95, 2.90, sz), (1.64, 5.80, 1.64))
    # Stainless overhead transfer pipe connecting each silo cleanly into the creamery wall!
    b.box((-3.00, 3.20, sz), (1.40, 0.14, 0.14), m["galv"])
    b.box((-3.95, 0.55, sz + 1.20), (0.42, 0.50, 0.24), m["iron"])  # bottom intake valve box

# --- 4. Interior: Stainless Pasteurizer Vats, Milk Crate Stacks & Quality-Test Lab Bench.
# A) Twin interior stainless pasteurizer vats along west wall (x: -2.05..-0.55, z: -3.60..-0.60).
for vz in (-2.90, -1.20):
    b.seen.lathe((-1.30, -vz), [(0.0, 0.68), (1.95, 0.68), (2.18, 0.32), (2.22, 0.0)], 12, m["steel"])
b.hit((-1.30, 1.10, -2.05), (1.44, 2.20, 3.20))
# B) Quality-testing stainless lab bench along east wall (x: +4.46..+5.20, z: +0.40..+3.20).
b.box((4.83, 0.45, 1.80), (0.70, 0.90, 2.76), m["steel"])
b.hit((4.83, 0.46, 1.80), (0.74, 0.92, 2.80))
# C) Stacked blue milk crates near rear dispatch bay (x: +3.80..+5.18, z: -4.20..-2.20).
for cz in (-3.60, -2.75):
    b.box((4.50, 0.54, cz), (1.10, 1.08, 0.72), m["tin_blue"])
b.hit((4.50, 0.54, -3.18), (1.14, 1.08, 1.60))

# --- 5. Practical sanitary plant lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly, lz), (0.38, 0.06, 0.16), m["lamp"])

b.done(
    "Farm milk depot: 11.0 x 10.0 m white-tiled creamery and bulk milk collection depot with "
    "twin 6.45 m vertical stainless raw-milk silos and transfer pipes, 1.80 m front tanker "
    "canopy (3.65 m clear), 3.20 x 3.40 m tanker bay, 1.44 x 2.30 m lab/dispatch door, "
    "2.40 x 2.80 m rear crate bay, interior stainless pasteurizer vats, and quality-test "
    "bench. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
