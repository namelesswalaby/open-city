"""Damhead upscale hillside duplex (12.0 x 9.0 m twin-gable stone & pale-render duplex
on a 1.50 m foundation skirt; pc-gemini-studio-003 Damhead 3/8). Two independent
reservoir-facing residences separated by a central stone party wall and shared twin-flue
chimney, each with a private front entrance onto a 0.95 m view deck, a rear street entry,
kitchen run, and closed upper sleeping loft.

Run with:  python art/build.py damhead_hillside_duplex

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1752 total (1104 seen, 648 solid-colonly); GLB 103628 bytes; build_seconds 0.07 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [12.44, 10.55, 9.15] m.
  - previews: front and back Workbench renders inspected; all 4 doors and twin gables clean.
  - Wall footprint: 12.00 x 9.00 m (x: -6.00..+6.00, z: -4.50..+4.50) on 1.50 m skirt
    (y: -1.50..0.00 m); twin pitched slate gables (ridge along Z, closed upper storey).
  - Overhangs: side eaves 0.22 m (<= 0.25 m); front timber view deck 0.95 m (<= 1.00 m);
    rear arrival hoods 0.60 m.
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      DOOR_A_FRONT centre (-3.00, 0.00, +4.50), 1.44 x 2.30 m, faces +z (West unit view)
      DOOR_B_FRONT centre (+3.00, 0.00, +4.50), 1.44 x 2.30 m, faces +z (East unit view)
      DOOR_A_REAR  centre (-3.00, 0.00, -4.50), 1.40 x 2.28 m, faces -z (West street)
      DOOR_B_REAR  centre (+3.00, 0.00, -4.50), 1.40 x 2.28 m, faces -z (East street)
  - Routes (0.70 x 1.80 m player):
      Each unit has a 3.20 m+ wide clear interior flow from front deck door to rear entry
      between its outer kitchen wall run and central party-wall hearth.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      UNIT_A_LOUNGE_POS  = (-2.20, 0.00, +1.10), facing (+1, 0, 0)  # unbaked sofa reserve
      UNIT_A_KITCHEN_POS = (-4.20, 0.00, -1.20), facing (-1, 0, 0)
      UNIT_B_LOUNGE_POS  = (+2.20, 0.00, +1.10), facing (-1, 0, 0)  # unbaked sofa reserve
      UNIT_B_KITCHEN_POS = (+4.20, 0.00, -1.20), facing (+1, 0, 0)
  - LIGHTS:
      (-3.00, 2.95, +1.60), (-3.00, 2.95, -2.00), (+3.00, 2.95, +1.60),
      (+3.00, 2.95, -2.00), (-3.00, 2.52, +4.85), (+3.00, 2.52, +4.85)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#928b7e",      # Damhead dressed upland stone ground storey
    "render": "#d6d0c4",      # pale lime render upper gable storey
    "footing": "#666056",     # 1.50 m stone hillside skirt
    "concrete": "#bab3a5",    # dressed string course, sills & lintels
    "seam": "#736c61",        # central chimney & party hearth stone
    "roof": "#3a424a",        # dark slate twin pitched roofs
    "timber": "#8a623c",      # cedar front view deck, privacy screen & doors
    "trim": "#2f393b",        # dark slate-green window mullions & balustrades
    "glass": "#24353e",       # reservoir-view windows
    "floor": "#9c9488",       # honed limestone interior floor
    "counter": "#4a5753",     # kitchen cabinetry
    "lamp": "#f6ecd2",        # warm duplex interior & porch lights
}

oc.reset()
SHINY = ("glass", "roof", "trim", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_hillside_duplex")

WX, WZ = 12.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.00..+6.00, z: -4.50..+4.50
T = 0.32
GF = 3.10
EAVES = 5.50                                            # 2-storey height (upper closed)
RISE = 1.60
Y_RIDGE = EAVES + RISE                                  # 7.10 m

DOOR_A_FRONT = (-3.00, 1.44, 2.30)
DOOR_B_FRONT = (3.00, 1.44, 2.30)
DOOR_A_REAR = (-3.00, 1.40, 2.28)
DOOR_B_REAR = (3.00, 1.40, 2.28)

UNIT_A_LOUNGE_POS = (-2.20, 0.00, 1.10)
UNIT_A_KITCHEN_POS = (-4.20, 0.00, -1.20)
UNIT_B_LOUNGE_POS = (2.20, 0.00, 1.10)
UNIT_B_KITCHEN_POS = (4.20, 0.00, -1.20)

LIGHTS = (
    (-3.00, 2.95, 1.60),
    (-3.00, 2.95, -2.00),
    (3.00, 2.95, 1.60),
    (3.00, 2.95, -2.00),
    (-3.00, 2.52, 4.85),
    (3.00, 2.52, 4.85),
)

def _clip_gaps(gaps, y0, y1):
    return [g for g in gaps if g[2] < y1 and g[3] > y0]

# --- 1. Continuous 1.50 m foundation skirt + 0.95 m front timber view deck.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})
b.box((0.0, -0.10, S + 0.475), (WX, 0.20, 0.95), m["footing"], solid=True,
      faces={"top": m["timber"]})
# Central deck privacy screen between Unit A and Unit B (x = 0.00, z: +4.50..+5.45).
b.box((0.0, 1.05, S + 0.475), (0.14, 2.10, 0.92), m["timber"], solid=True)

# --- 2. Ground Storey (stone 0..3.10 m) + Closed Upper Storey (pale lime render 3.10..5.50 m).
front_gaps = [
    (DOOR_A_FRONT[0], DOOR_A_FRONT[1], 0.0, DOOR_A_FRONT[2]),
    (DOOR_B_FRONT[0], DOOR_B_FRONT[1], 0.0, DOOR_B_FRONT[2]),
    (-1.15, 1.40, 0.70, 2.30), (1.15, 1.40, 0.70, 2.30),
    (-4.85, 1.15, 0.85, 2.30), (4.85, 1.15, 0.85, 2.30),
]
back_gaps = [
    (DOOR_A_REAR[0], DOOR_A_REAR[1], 0.0, DOOR_A_REAR[2]),
    (DOOR_B_REAR[0], DOOR_B_REAR[1], 0.0, DOOR_B_REAR[2]),
    (-1.20, 1.20, 1.10, 2.28), (1.20, 1.20, 1.10, 2.28),
]
side_gaps = [(0.60, 1.50, 0.95, 2.28)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=_clip_gaps(front_gaps, 0.0, GF), thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=_clip_gaps(back_gaps, 0.0, GF), thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=_clip_gaps(side_gaps, 0.0, GF), thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=_clip_gaps(side_gaps, 0.0, GF), thick=T)
# Central party wall dividing Unit A and Unit B cleanly.
b.wall("z", 0.0, N + T, S - T, GF, m["siding"], thick=0.28)
# Solid upper storey (closed volume, no fake walkable stairs).
b.box((0.0, GF + (EAVES - GF) / 2, 0.0), (WX, EAVES - GF, WZ), m["render"], solid=True)
# Dressed stone string course separating ground stone from upper lime render.
b.box((0.0, GF, S + 0.02), (WX + 0.08, 0.14, 0.08), m["concrete"])
b.box((0.0, GF, N - 0.02), (WX + 0.08, 0.14, 0.08), m["concrete"])

# Upper-storey panoramic reservoir windows (recessed visual panels on closed upper volume).
for ux in (-3.00, 3.00):
    b.box((ux, 4.35, S + 0.02), (3.40, 1.45, 0.04), m["glass"])
    b.box((ux, 4.35, S + 0.03), (0.06, 1.48, 0.06), m["trim"])
    b.box((ux, 5.14, S + 0.03), (3.60, 0.14, 0.08), m["concrete"])
    b.box((ux, 4.35, N - 0.02), (2.20, 1.20, 0.04), m["glass"])

# Ground-floor window glazing & door leaves / hoods.
for gx, gw, gs, gh in ((-1.15, 1.40, 0.70, 2.30), (1.15, 1.40, 0.70, 2.30),
                       (-4.85, 1.15, 0.85, 2.30), (4.85, 1.15, 0.85, 2.30)):
    b.box((gx, (gs + gh) / 2, S - 0.16), (gw, gh - gs, 0.035), m["glass"])
for gx in (-1.20, 1.20):
    b.box((gx, 1.69, N + 0.16), (1.20, 1.18, 0.035), m["glass"])
for sx, x_in in ((-1, W + 0.16), (1, E - 0.16)):
    b.box((x_in, 1.615, 0.60), (0.035, 1.33, 1.50), m["glass"])
for dx in (-3.00, 3.00):
    b.box((dx, 2.48, S + 0.42), (2.00, 0.10, 0.84), m["roof"], solid=True)
    b.box((dx, 2.44, N - 0.30), (1.90, 0.10, 0.60), m["roof"], solid=True)
    b.box((dx + 1.10, 1.12, N - 0.045), (0.78, 2.22, 0.045), m["timber"])

# --- 3. Twin Pitched Slate Gables (one over Unit A x:-6..0, one over Unit B x:0..+6) + Shared Chimney.
ROOF_Z = WZ / 2 + 0.24
R_THICK = 0.09
SLOPE = RISE / 3.00
for cx, ox_l, ox_r in ((-3.00, -0.22, 0.0), (3.00, 0.0, 0.22)):
    b.gable((cx, EAVES, 0.0), (6.00, WZ), RISE, m["render"], ridge="z", ends=m["render"], solid=False)
    xl, xr = cx - 3.00 + ox_l, cx + 3.00 + ox_r
    yl = Y_RIDGE - SLOPE * (cx - xl)
    yr = Y_RIDGE - SLOPE * (xr - cx)
    b.slab([(xl, ROOF_Z), (cx, ROOF_Z), (cx, -ROOF_Z), (xl, -ROOF_Z)],
           yl, Y_RIDGE + R_THICK, m["roof"], solid=True,
           bottom_y=[yl, Y_RIDGE, Y_RIDGE, yl],
           top_y=[yl + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, yl + R_THICK])
    b.slab([(cx, ROOF_Z), (xr, ROOF_Z), (xr, -ROOF_Z), (cx, -ROOF_Z)],
           yr, Y_RIDGE + R_THICK, m["roof"], solid=True,
           bottom_y=[Y_RIDGE, yr, yr, Y_RIDGE],
           top_y=[Y_RIDGE + R_THICK, yr + R_THICK, yr + R_THICK, Y_RIDGE + R_THICK])
    b.box((cx, Y_RIDGE + R_THICK + 0.02, 0.0), (0.18, 0.05, 2 * ROOF_Z), m["concrete"])
# Shared central stone chimney rising between the two gables.
b.box((0.0, 6.45, -1.40), (0.90, 2.40, 1.30), m["seam"], solid=True)

# --- 4. Interior Fixtures (mirror-paired kitchens & party-wall hearths).
for sx in (-1, 1):
    # Outer wall kitchen run (x: ±5.04..±5.66, z: -2.80..+0.40).
    b.box((sx * 5.35, 0.44, -1.20), (0.60, 0.88, 3.16), m["counter"])
    b.box((sx * 5.35, 0.90, -1.20), (0.64, 0.04, 3.20), m["concrete"])
    b.hit((sx * 5.35, 0.46, -1.20), (0.64, 0.92, 3.20))
    # Party-wall hearth breast (x: ±0.14..±0.64, z: +0.30..+1.90).
    b.box((sx * 0.39, 1.55, 1.10), (0.50, 3.10, 1.56), m["seam"], solid=True)

# --- 5. Practical lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.22, 0.04, 0.22), m["trim"])
    b.box((lx, ly, lz), (0.14, 0.04, 0.14), m["lamp"])

b.done(
    "Damhead hillside duplex: 12.0 x 9.0 m twin-gable stone and lime-render duplex on a "
    "1.50 m foundation skirt, two independent reservoir-facing residences separated by a stone "
    "party wall and shared chimney, 0.95 m front timber view deck with privacy screen, four "
    "open doors (two front 1.44 x 2.30 m, two rear 1.40 x 2.28 m), outer kitchen runs, and "
    "party-wall hearths. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
