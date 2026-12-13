"""Damhead upscale penthouse flats (13.0 x 10.0 m three-storey dressed stone, glass &
zinc residential block on a 1.50 m foundation skirt; pc-gemini-studio-003 Damhead 4/8).
Features a walkable ground-floor concierge lobby, mailbox wall, and closed lift core
serving two closed middle flat floors with cantilevered reservoir-view balconies and a
recessed glazed penthouse crown.

Run with:  python art/build.py damhead_penthouse_flats

Measured verification (Blender 5.3.0 headless build & preview inspection; Godot runtime untested):
  - triangles: 1572 total (1056 seen, 516 solid-colonly); GLB 93496 bytes; build_seconds 0.11 s.
  - bounding size_m (Blender X,Y,Z = game X,Z,Y): [13.28, 11.59, 10.97] m.
  - previews: front and back Workbench renders inspected; lobby doors, balconies and penthouse crown clean.
  - Wall footprint: 13.00 x 10.00 m (x: -6.50..+6.50, z: -5.00..+5.00) on 1.50 m skirt
    (y: -1.50..0.00 m); middle closed storey y=3.30..6.30 m with 0.85 m front balconies;
    setback closed penthouse crown 9.40 x 6.40 m at y=6.30..9.15 m.
  - Overhangs: side projections <= 0.24 m; front entrance marquee 0.95 m (<= 1.00 m);
    upper balcony projections 0.85 m (<= 1.00 m).
  - Ground datum & doors (open in seen & solid-colonly, flush at y=0.00 m):
      DOOR      centre (0.00, 0.00, +5.00), 1.70 x 2.40 m, faces +z (main promenade lobby)
      REAR_DOOR centre (0.00, 0.00, -5.00), 1.44 x 2.30 m, faces -z (rear resident arrival)
  - Routes (0.70 x 1.80 m player):
      Direct 3.40 m+ central lobby axis from DOOR to REAR_DOOR, clear 2.10 m approach to
      concierge desk, mailbox wall, and closed elevator core.
  - Reserved interaction & seating positions (all >= 0.90 m apart):
      CONCIERGE_GUEST_POS = (-3.40, 0.00, +1.15), facing (0, 0, -1)
      CONCIERGE_STAFF_POS = (-3.40, 0.00, -1.05), facing (0, 0, +1)
      MAILBOX_POS         = (-4.90, 0.00, +2.30), facing (-1, 0, 0)
      LIFT_CALL_POS       = (+2.65, 0.00, -0.10), facing (+1, 0, 0)
      LOBBY_LOUNGE_POS    = (+3.90, 0.00, +3.10), facing (-1, 0, 0)  # unbaked sofa reserve
  - LIGHTS:
      (0.00, 3.08, +2.80), (0.00, 3.08, -2.40), (-3.50, 3.08, +0.20),
      (+2.60, 3.08, +0.20), (0.00, 2.66, +5.45)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#a29b8e",      # pale ashlar limestone facade
    "footing": "#666056",     # 1.50 m hillside stone skirt
    "concrete": "#c6bfb2",    # crisp slab bands, lintels & balcony decks
    "seam": "#7a7469",        # recessed stone pilasters
    "roof": "#30353a",        # dark zinc penthouse fascia & entrance marquee
    "trim": "#2b2f33",        # bronze-black mullions & lift frames
    "timber": "#8b633c",      # walnut concierge paneling & ceiling soffits
    "floor": "#b4ada0",       # polished limestone lobby floor
    "glass": "#21333d",       # full-height lobby & penthouse glazing
    "steel": "#aeb6ba",       # brushed bronze-steel lift doors
    "tin_yellow": "#c79e4a",  # brass resident mailboxes
    "counter": "#41494a",     # dark stone concierge desk
    "lamp": "#f7eed6",        # warm lobby downlights
}

oc.reset()
SHINY = ("glass", "roof", "trim", "steel", "lamp")
m = {role: oc.mat(role, c, rough=0.34 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_penthouse_flats")

WX, WZ = 13.0, 10.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2          # x: -6.50..+6.50, z: -5.00..+5.00
T = 0.34
GF = 3.30
L2_TOP = 6.30
PH_TOP = 9.15

DOOR = (0.00, 1.70, 2.40)
REAR_DOOR = (0.00, 1.44, 2.30)

CONCIERGE_GUEST_POS = (-3.40, 0.00, 1.15)
CONCIERGE_STAFF_POS = (-3.40, 0.00, -1.05)
MAILBOX_POS = (-4.90, 0.00, 2.30)
LIFT_CALL_POS = (2.65, 0.00, -0.10)
LOBBY_LOUNGE_POS = (3.90, 0.00, 3.10)

LIGHTS = (
    (0.00, 3.08, 2.80),
    (0.00, 3.08, -2.40),
    (-3.50, 3.08, 0.20),
    (2.60, 3.08, 0.20),
    (0.00, 2.66, 5.45),
)

# --- 1. Continuous 1.50 m stone foundation skirt & polished lobby floor.
b.box((0.0, -0.75, 0.0), (WX + 0.16, 1.50, WZ + 0.16), m["footing"], solid=True,
      faces={"top": m["floor"]})

# --- 2. Ground-Floor Walkable Lobby Walls (0.00..3.30 m).
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    (-3.85, 3.20, 0.45, 2.55),
    (3.85, 3.20, 0.45, 2.55),
]
back_gaps = [
    (REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
    (-3.80, 2.60, 1.10, 2.40),
    (3.80, 2.60, 1.10, 2.40),
]
side_gaps = [(2.10, 2.20, 0.70, 2.45), (-2.10, 2.20, 0.70, 2.45)]

b.wall("x", S - T / 2, W, E, GF, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, GF, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, GF, m["siding"], gaps=side_gaps, thick=T)

# Ground glazing & sleek front marquee (0.95 m <= 1.00 m).
for gx in (-3.85, 3.85):
    b.box((gx, 1.50, S - 0.17), (3.20, 2.10, 0.035), m["glass"])
    b.box((gx, 1.50, S - 0.17), (0.05, 2.10, 0.06), m["trim"])
for gx in (-3.80, 3.80):
    b.box((gx, 1.75, N + 0.17), (2.60, 1.30, 0.035), m["glass"])
for sz in (-2.10, 2.10):
    b.box((W + 0.17, 1.575, sz), (0.035, 1.75, 2.20), m["glass"])
    b.box((E - 0.17, 1.575, sz), (0.035, 1.75, 2.20), m["glass"])
b.box((0.0, 2.74, S + 0.475), (3.40, 0.14, 0.95), m["roof"], solid=True, faces={"bottom": m["timber"]})
b.box((0.0, 2.52, N - 0.32), (2.20, 0.10, 0.64), m["roof"], solid=True)

# --- 3. Closed Second Storey (3.30..6.30 m) with Two Cantilevered Front Balconies (0.85 m).
b.box((0.0, (GF + L2_TOP) / 2, 0.0), (WX, L2_TOP - GF, WZ), m["siding"], solid=True)
b.box((0.0, GF, 0.0), (WX + 0.24, 0.18, WZ + 0.24), m["concrete"])
b.box((0.0, L2_TOP, 0.0), (WX + 0.28, 0.20, WZ + 0.28), m["concrete"])
for bx in (-3.40, 3.40):
    # Glazed middle flat bays & cantilevered concrete balconies (+Z, 0.85 m <= 1.00 m).
    b.box((bx, 4.80, S + 0.02), (4.40, 2.10, 0.04), m["glass"])
    b.box((bx, 4.80, S + 0.03), (0.06, 2.12, 0.06), m["trim"])
    b.box((bx, GF + 0.14, S + 0.425), (4.60, 0.18, 0.85), m["concrete"], solid=True)
    b.box((bx, GF + 0.72, S + 0.82), (4.56, 0.96, 0.04), m["glass"])
    b.box((bx, GF + 1.22, S + 0.82), (4.60, 0.05, 0.06), m["trim"])
    b.box((bx, 4.80, N - 0.02), (3.40, 1.50, 0.04), m["glass"])

# --- 4. Setback Glazed Penthouse Crown (9.40 x 6.40 m, y = 6.30..9.15 m, closed).
PW, PD = 9.40, 6.40
b.box((0.0, (L2_TOP + PH_TOP) / 2, -0.40), (PW, PH_TOP - L2_TOP, PD), m["timber"], solid=True)
b.box((0.0, 7.75, -0.40 + PD / 2 + 0.02), (PW - 0.70, 2.00, 0.04), m["glass"])
for mx in (-2.80, 0.00, 2.80):
    b.box((mx, 7.75, -0.40 + PD / 2 + 0.03), (0.07, 2.04, 0.06), m["trim"])
b.box((0.0, 7.75, -0.40 - PD / 2 - 0.02), (PW - 1.60, 1.60, 0.04), m["glass"])
# Cantilevered dark-zinc penthouse flat roof & wrap-around roof terrace glass guard.
b.box((0.0, PH_TOP + 0.16, -0.40), (PW + 0.90, 0.32, PD + 1.10), m["roof"], solid=True,
      faces={"bottom": m["timber"]})
b.box((0.0, L2_TOP + 0.58, S - 0.12), (WX - 0.30, 0.96, 0.04), m["glass"])
b.box((0.0, L2_TOP + 1.08, S - 0.12), (WX - 0.26, 0.05, 0.06), m["trim"])

# --- 5. Ground Lobby Interior: Concierge Desk, Brass Mailboxes & Closed Lift Core.
# A) Concierge desk (x: -4.60..-2.20, z: -0.45..+0.30).
b.box((-3.40, 0.48, -0.08), (2.36, 0.96, 0.70), m["counter"])
b.box((-3.40, 0.98, -0.08), (2.42, 0.05, 0.76), m["timber"])
b.hit((-3.40, 0.50, -0.08), (2.42, 1.00, 0.76))

# B) Residents' brass mailbox bank along west wall (x: -6.14..-5.76, z: +1.10..+3.50).
b.box((-5.95, 1.25, 2.30), (0.34, 1.50, 2.36), m["timber"])
b.box((-5.77, 1.32, 2.30), (0.04, 1.16, 2.10), m["tin_yellow"])
b.hit((-5.95, 1.25, 2.30), (0.38, 2.00, 2.40))

# C) Closed twin-lift elevator core on east wall (x: +3.85..+6.16, z: -2.00..+1.80).
b.box((5.00, GF / 2, -0.10), (2.30, GF, 3.80), m["timber"], solid=True)
for lz in (-1.05, 0.85):
    b.box((3.83, 1.15, lz), (0.05, 2.28, 1.16), m["steel"])
    b.box((3.82, 1.15, lz), (0.06, 2.28, 0.03), m["trim"])

# --- 6. Practical lobby lights matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, ly + 0.04, lz), (0.24, 0.04, 0.24), m["trim"])
    b.box((lx, ly, lz), (0.16, 0.04, 0.16), m["lamp"])

b.done(
    "Damhead penthouse flats: 13.0 x 10.0 m three-storey stone, glass and dark-zinc block "
    "on a 1.50 m hillside skirt, walkable concierge lobby with 1.70 x 2.40 m front entrance, "
    "1.44 x 2.30 m rear resident door, concierge desk, brass mailboxes, closed twin-lift core, "
    "cantilevered 0.85 m second-storey balconies, and setback glazed penthouse crown. "
    "Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
