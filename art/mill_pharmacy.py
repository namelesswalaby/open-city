"""Tolvermill's independent village pharmacy, converted from an older one-storey timber
shop so Wendwater shift workers can pick up prescriptions on their way home (GEMINI-NEXT.md,
item 1). Nothing named or lettered; no crosses, decorative signs or corporate lab clutter.

Run with:  python art/build.py mill_pharmacy
Writes mods/base/models/mill_pharmacy.glb and its record to art/data/.

An 8.0 x 8.0 m weathered timber clapboard shop with a front-facing gable roof (side eaves
0.20 m) and an older corniced shopfront frieze. The street front (+z) shows the change of
use directly: on the west side, the original timber shopfront display window with recessed
wainscot bulkheads and mullions; on the east side, fresh clapboard infill around a newer
level-threshold accessible entrance (1.52 x 2.32 m clear, dark-anodized aluminum frame,
pinned-open door leaf, tactile concrete apron and 0.82 m cantilevered metal canopy).

Inside (3.00 m ceiling): a wide unobstructed 4.66 m floor from the entrance to the counter
with full turning room, a reserved waiting seat bay along the east wall (no baked bench),
one low 1.16 m OTC shelf run in the west bay, a main counter split into a clear till and a
lowered prescription pickup counter (standing marks 1.95 m apart), a private consultation
nook immediately beside the pickup counter, and a separate lockable rear stock room with a
reinforced deadbolt/cipher door and temperature-control condenser outside, plus a rear
staff/delivery entrance along the east passage.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the street front to
+z. Zero on the ground at floor centre threshold level.

Roles: "boards", "board_line", "patch", "trim", "alu", "roof", "galv", "steel", "upvc",
"glass", "dark", "floor", "concrete", "footing", "timber", "counter", "shelf", "sign",
"tin_blue", "tin_green", "sack", "amber", "lamp".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "boards": "#dfd6be",
    "board_line": "#bfb59c",
    "patch": "#eadab5",
    "trim": "#435d55",
    "alu": "#34393c",
    "roof": "#4c5150",
    "galv": "#8f979a",
    "steel": "#b8c0c2",
    "upvc": "#eaece8",
    "glass": "#273338",
    "dark": "#1b1a19",
    "floor": "#b9b09c",
    "concrete": "#9c978c",
    "footing": "#787368",
    "timber": "#6e5237",
    "counter": "#526d63",
    "shelf": "#d9d6cd",
    "sign": "#334942",
    "tin_blue": "#3d6b8e",
    "tin_green": "#4e7a58",
    "sack": "#c7ab7e",
    "amber": "#8e5529",
    "lamp": "#f2eedb",
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "alu", "upvc", "amber", "lamp")
m = {role: oc.mat(role, c, rough=0.36 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("mill_pharmacy")

WX, WZ = 8.0, 8.0                   # 8.0 m wide along x, 8.0 m deep along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.20                            # exterior timber stud wall thickness
GF = 3.00                           # interior ceiling height
EAVES = 3.30                        # side wall-plate height
RISE = 1.15                         # front-facing gable rise (underside ridge 4.45 m)
SLOPE = RISE / (WX / 2)
Y_RIDGE = EAVES + RISE

# Doorways (all open on both seen and solid-colonly meshes, zero glass across openings):
DOOR = (1.45, 1.52, 2.32)           # newer accessible front entrance at z = +4.00
BACK_DOOR = (3.02, 1.08, 2.25)      # rear staff/delivery entrance at z = -4.00
NOOK_DOOR = (-2.48, 1.06, 2.26)     # consultation nook doorway at z = -0.35
STOCK_DOOR = (1.40, 0.98, 2.22)     # lockable stock room doorway at z = -2.52

# Interaction standing marks (all >= 0.90 m apart; checked with 0.70 x 1.80 m player):
TILL_FRONT = (1.15, 0.00, -0.05)    # faces -z (0, 0, -1) toward clear till
PICKUP_FRONT = (-0.80, 0.00, -0.05) # faces -z (0, 0, -1) toward prescription pickup counter
CONSULT_POS = (-2.55, 0.00, -1.30)  # faces -x (-1, 0, 0) inside private consultation nook
SHELF_BROWSE = (-1.05, 0.00, 1.50)  # faces -x (-1, 0, 0) at low OTC shelf run

# Reserved unbaked waiting seat position (1.70 m wide x 0.88 m high x 0.59 m deep clear bay):
WAITING_SEAT_POS = (3.40, 0.00, 1.95)
WAITING_SEAT_FACING = (-1.0, 0.0, 0.0)

LIGHTS = (
    (1.10, 2.88, 1.85),             # accessible entry, turning space & waiting bay
    (-1.95, 2.88, 1.85),            # older storefront window & low OTC shelf run
    (0.25, 2.88, -0.95),            # till & prescription pickup counter
    (-2.85, 2.88, -1.30),           # private consultation nook
)

# --- 1. Foundation footing to y = -1.20 m (flush at y = 0.000) & clean commercial floor.
# Extends 0.12 m round sides/rear and 0.36 m out front (+z) as a flush accessible threshold apron.
FOOT_Z0, FOOT_Z1 = N - 0.12, S + 0.36
b.box((0.0, -0.60, (FOOT_Z0 + FOOT_Z1) / 2),
      (WX + 0.24, 1.20, FOOT_Z1 - FOOT_Z0), m["footing"], solid=True,
      faces={"top": m["concrete"]})

IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x: -3.80..+3.80, z: -3.80..+3.80
# Main shop vinyl/linoleum floor skim (seen only) + timber floor remnant in stock room.
b.box((0.0, 0.003, 0.675), (WX - 2 * T - 0.02, 0.006, 6.25), m["floor"])
b.box((0.0, 0.003, -3.125), (WX - 2 * T - 0.02, 0.006, 1.33), m["timber"])
# Flush non-slip tactile threshold strip outside & inside the newer accessible entrance.
b.box((DOOR[0], 0.004, S + 0.16), (DOOR[1] + 0.24, 0.006, 0.30), m["alu"])

# --- 2. Exterior walls up to EAVES (3.30 m) with physical doorway & window gaps.
OLD_WIN = (-2.00, 2.60, 0.72, 2.38) # original wide timber shopfront window
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    OLD_WIN,
]
back_gaps = [
    (BACK_DOOR[0], BACK_DOOR[1], 0.0, BACK_DOOR[2]),
    (-0.55, 0.90, 1.72, 2.28),      # high frosted/barred stock-room daylight transom
]
west_gaps = [
    (1.65, 1.25, 0.92, 2.28),       # west retail daylight window
    (-1.30, 0.96, 1.18, 2.24),      # frosted privacy window in consultation nook
]
east_gaps = [
    (1.95, 1.40, 1.04, 2.28),       # east waiting-area window (sill above 0.88 m bench)
    (-1.05, 1.05, 1.16, 2.24),      # east dispensary side window
]

b.wall("x", S - T / 2, W, E, EAVES, m["boards"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["boards"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["boards"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["boards"], gaps=east_gaps, thick=T)

# Ground-floor ceiling slab (solid: attic space is closed).
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["upvc"], solid=True)


def lines(a0, a1, top_y, gaps, put):
    """Clapboard shadow lines every 0.25 m along timber walls, broken cleanly round openings."""
    for i in range(1, int(top_y / 0.25) + 1):
        y = 0.25 * i
        if y >= top_y - 0.05:
            continue
        cuts = sorted(
            (mid - w / 2 - 0.09, mid + w / 2 + 0.09)
            for mid, w, sill, head in gaps
            if sill - 0.09 < y < head + 0.09
        )
        u = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 > u + 0.05:
                put((u + c0) / 2, y, c0 - u)
            u = max(u, c1)


FRONT_SPECIAL = [
    (-2.00, 2.84, 0.0, 0.78),       # older timber bulkhead wainscot below shop window
    (DOOR[0], 2.34, 0.0, 2.74),     # newer accessible entrance conversion infill & canopy
    (0.0, 6.80, 2.86, 3.32),        # older shopfront sign frieze band
]
BACK_HOOD_BAND = [(BACK_DOOR[0], 1.56, 2.26, 2.66)]

lines(W + 0.14, E - 0.14, EAVES, front_gaps + FRONT_SPECIAL,
      lambda u, y, n: b.box((u, y, S + 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(W + 0.14, E - 0.14, EAVES, back_gaps + BACK_HOOD_BAND,
      lambda u, y, n: b.box((u, y, N - 0.01), (n, 0.02, 0.02), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, west_gaps,
      lambda u, y, n: b.box((W - 0.01, y, u), (0.02, 0.02, n), m["board_line"]))
lines(N + 0.14, S - 0.14, EAVES, east_gaps,
      lambda u, y, n: b.box((E + 0.01, y, u), (0.02, 0.02, n), m["board_line"]))

# Traditional corner trim boards on the older 8 x 8 m timber shell.
for cx in (W + 0.07, E - 0.07):
    for cz in (N + 0.07, S - 0.07):
        b.box((cx, EAVES / 2, cz), (0.18, EAVES, 0.18), m["trim"])

# --- 3. Exterior Contrast: Older West Storefront vs Newer East Accessible Entrance.
# A) Older West Timber Storefront (x = -2.00, width = 2.60 m):
# Recessed painted-timber wainscot panels below window, deep moulded sill, cornice & mullions.
b.box((-2.00, 0.35, S + 0.016), (2.78, 0.70, 0.032), m["trim"])
for px in (-2.84, -2.00, -1.16):
    b.box((px, 0.36, S + 0.034), (0.72, 0.46, 0.014), m["boards"])
b.box((-2.00, 0.71, S + 0.055), (2.88, 0.07, 0.13), m["trim"])          # deep traditional sill
b.box((-2.00, 1.55, S - T / 2), (2.60, 1.66, 0.035), m["glass"])
for sx in (-1, 1):
    b.box((-2.00 + sx * 1.35, 1.55, S + 0.025), (0.10, 1.66, 0.06), m["trim"])
for dx in (-0.44, 0.44):
    b.box((-2.00 + dx, 1.55, S - T / 2), (0.055, 1.66, 0.07), m["trim"])
b.box((-2.00, 2.43, S + 0.045), (2.92, 0.11, 0.11), m["trim"])          # traditional window cornice
# Interior window-display sill ledge with three modest amber apothecary bottles (no signs/crosses).
b.box((-2.00, 0.72, S - T - 0.07), (2.56, 0.04, 0.14), m["timber"])
for bx, bh in ((-2.55, 0.20), (-2.00, 0.24), (-1.45, 0.18)):
    b.seen.lathe((bx, -(S - T - 0.07)),
                 [(0.74, 0.045), (0.74 + bh * 0.7, 0.045),
                  (0.74 + bh * 0.82, 0.022), (0.74 + bh, 0.025)], 8, m["amber"])
b.hit((-2.00, 0.50, S - T - 0.07), (2.56, 1.00, 0.14))

# Older corniced timber sign frieze across the upper shopfront (blank, unlettered).
b.box((0.0, 3.09, S + 0.03), (6.72, 0.38, 0.05), m["sign"])
for dy in (-0.20, 0.20):
    b.box((0.0, 3.09 + dy, S + 0.05), (6.86, 0.05, 0.05), m["trim"])

# B) Newer East Accessible Entrance Conversion (DOOR centred at x = +1.45, 1.52 x 2.32 m clear):
# Fresh replacement clapboard patch strips flanking the widened modern aluminum portal.
for py in (0.28, 0.56, 0.84, 1.12, 1.40, 1.68, 1.96, 2.24):
    b.box((0.46, py, S + 0.015), (0.30, 0.22, 0.018), m["patch"])
    b.box((2.44, py, S + 0.015), (0.30, 0.22, 0.018), m["patch"])
for sx in (-1, 1):
    b.box((DOOR[0] + sx * (DOOR[1] / 2 + 0.045), DOOR[2] / 2, S + 0.01),
          (0.09, DOOR[2], T + 0.06), m["alu"])
b.box((DOOR[0], DOOR[2] + 0.045, S + 0.01), (DOOR[1] + 0.18, 0.09, T + 0.06), m["alu"])
# Accessible automatic-opener push plate mounted on west latch pier (pure visual hardware).
b.box((0.48, 1.02, S + 0.035), (0.11, 0.16, 0.03), m["steel"])
b.box((0.48, 1.02, S + 0.052), (0.07, 0.07, 0.01), m["tin_blue"])
# Modern wide aluminum-and-glass door leaf pinned 180 deg open flat against east front pier.
b.box((DOOR[0] + DOOR[1] / 2 + 0.56, 1.14, S + 0.055), (0.96, 2.24, 0.045), m["alu"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.56, 1.30, S + 0.055), (0.76, 1.58, 0.052), m["glass"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.92, 1.02, S + 0.09), (0.04, 0.22, 0.04), m["steel"])

# Newer cantilevered galvanized-and-aluminum accessible weather canopy (0.82 m projection <= 1.0 m).
CZ = S + 0.82
b.box((DOOR[0], 2.52, (S + CZ) / 2), (2.26, 0.08, CZ - S), m["alu"], solid=True,
      faces={"bottom": m["upvc"], "top": m["galv"]})
b.box((DOOR[0], 2.475, S + 0.42), (0.84, 0.012, 0.12), m["lamp"])       # entry downlight strip
for sx in (-1, 1):
    rx = DOOR[0] + sx * 0.96
    b.beam((rx, 2.82, S + 0.02), (rx, 2.56, CZ - 0.10), 0.03, 0.03, m["steel"])


# Side and rear windows + rear delivery door.
def frame_window_z(x_face, out_dir, mid_z, w, sill, head, frosted=False):
    h = head - sill
    ym = (sill + head) / 2
    gmat = m["upvc"] if frosted else m["glass"]
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.035, h, w), gmat)
    b.box((x_face + out_dir * 0.035, sill - 0.03, mid_z), (0.09, 0.06, w + 0.14), m["trim"])
    b.box((x_face + out_dir * 0.02, head + 0.035, mid_z), (0.05, 0.08, w + 0.14), m["trim"])
    for sz in (-1, 1):
        b.box((x_face + out_dir * 0.02, ym, mid_z + sz * (w / 2 + 0.035)), (0.05, h, 0.07), m["trim"])
    b.box((x_face - out_dir * (T / 2), ym, mid_z), (0.06, h, 0.045), m["trim"])


frame_window_z(W, -1, 1.65, 1.25, 0.92, 2.28, frosted=False)
frame_window_z(W, -1, -1.30, 0.96, 1.18, 2.24, frosted=True)           # opaque consultation glazing
frame_window_z(E, 1, 1.95, 1.40, 1.04, 2.28, frosted=False)
frame_window_z(E, 1, -1.05, 1.05, 1.16, 2.24, frosted=False)

# High barred stock-room rear transom window (x = -0.55, y = 1.72..2.28).
b.box((-0.55, 2.00, N + T / 2), (0.90, 0.56, 0.035), m["upvc"])
b.box((-0.55, 1.69, N - 0.03), (1.04, 0.06, 0.08), m["trim"])
b.box((-0.55, 2.31, N - 0.02), (1.04, 0.07, 0.05), m["trim"])
for bx in (-0.82, -0.55, -0.28):
    b.box((bx, 2.00, N - 0.02), (0.025, 0.56, 0.025), m["alu"])        # security bars

# Rear staff/delivery doorway (BACK_DOOR at x = +3.02, z = -4.00, clear 1.08 x 2.25 m) + hood.
for sx in (-1, 1):
    b.box((BACK_DOOR[0] + sx * (BACK_DOOR[1] / 2 + 0.045), BACK_DOOR[2] / 2, N - 0.02),
          (0.09, BACK_DOOR[2], 0.06), m["trim"])
b.box((BACK_DOOR[0], BACK_DOOR[2] + 0.045, N - 0.02),
      (BACK_DOOR[1] + 0.18, 0.09, 0.06), m["trim"])
# Steel-clad rear door leaf swung 180 deg flat against rear wall (x in [+1.36, +2.36]).
b.box((BACK_DOOR[0] - BACK_DOOR[1] - 0.08, 1.11, N - 0.045), (0.98, 2.20, 0.045), m["galv"])
b.box((BACK_DOOR[0] - BACK_DOOR[1] - 0.46, 1.02, N - 0.08), (0.04, 0.14, 0.04), m["alu"])
b.slab(
    [(BACK_DOOR[0] - 0.74, N), (BACK_DOOR[0] + 0.74, N),
     (BACK_DOOR[0] + 0.74, N - 0.46), (BACK_DOOR[0] - 0.74, N - 0.46)],
    2.36, 2.54, m["galv"],
    bottom_y=[2.48, 2.48, 2.36, 2.36],
    top_y=[2.54, 2.54, 2.42, 2.42],
)

# Rear exterior projections: compact split-system HVAC condenser for medication temperature
# control (x = -2.20, z in [-4.52, -4.12]) + electric meter cabinet (x = +0.85, z = -4.05).
b.box((-2.20, -0.60, -4.32), (1.04, 1.20, 0.40), m["concrete"], solid=True)
b.box((-2.20, 0.36, -4.31), (0.86, 0.72, 0.36), m["galv"], solid=True)
b.box((-2.20, 0.38, -4.495), (0.50, 0.50, 0.02), m["dark"])            # condenser fan grille
b.box((-1.68, 0.92, -4.04), (0.06, 1.25, 0.06), m["alu"])              # insulated refrigerant line
b.box((0.85, 1.42, N - 0.05), (0.34, 0.46, 0.10), m["galv"])           # electric meter box
b.box((0.85, 2.35, N - 0.035), (0.045, 1.40, 0.045), m["galv"])

# --- 4. Front-facing gable roof (ridge="z", side eaves 0.20 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["boards"],
        ridge="z", ends=m["boards"], solid=False)
for iy in (1, 2, 3):
    gy = EAVES + 0.25 * iy
    half_w = (Y_RIDGE - gy) / SLOPE - 0.18
    if half_w > 0.35:
        for gz in (S + 0.01, N - 0.01):
            if abs(gy - 3.80) > 0.18:
                b.box((0.0, gy, gz), (2 * half_w, 0.02, 0.02), m["board_line"])
for gz, out_dir in ((S, 1), (N, -1)):
    b.box((0.0, 3.82, gz + out_dir * 0.02), (0.44, 0.44, 0.04), m["trim"])
    b.box((0.0, 3.82, gz + out_dir * 0.035), (0.32, 0.32, 0.02), m["dark"])

ROOF_X = WX / 2 + 0.20              # 4.20 m (0.20 m side overhang)
ROOF_Z = WZ / 2 + 0.22              # 4.22 m (0.22 m front/rear gable verge)
Y_EAVE = Y_RIDGE - SLOPE * ROOF_X   # 3.242 m underside at x = +-4.20
ROOF_THICK = 0.08                   # top ridge at 4.53 m

b.slab(
    [(-ROOF_X, ROOF_Z), (0.0, ROOF_Z), (0.0, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_EAVE, Y_RIDGE, Y_RIDGE, Y_EAVE],
    top_y=[Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK,
           Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK],
)
b.slab(
    [(0.0, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, -ROOF_Z), (0.0, -ROOF_Z)],
    Y_EAVE, Y_RIDGE + ROOF_THICK, m["roof"], solid=True,
    bottom_y=[Y_RIDGE, Y_EAVE, Y_EAVE, Y_RIDGE],
    top_y=[Y_RIDGE + ROOF_THICK, Y_EAVE + ROOF_THICK,
           Y_EAVE + ROOF_THICK, Y_RIDGE + ROOF_THICK],
)
b.box((0.0, Y_RIDGE + ROOF_THICK + 0.015, 0.0), (0.20, 0.04, 2 * ROOF_Z + 0.02), m["roof"])
for sz in (-1, 1):
    vz = sz * (ROOF_Z - 0.03)
    for sx in (-1, 1):
        b.beam((0.0, Y_RIDGE + 0.04, vz), (sx * ROOF_X, Y_EAVE + 0.04, vz), 0.05, 0.09, m["trim"])
for sx in (-1, 1):                              # side fascias within +-4.22 m (<= 0.25 m overhang)
    b.box((sx * (ROOF_X + 0.01), Y_EAVE + 0.04, 0.0), (0.02, 0.08, 2 * ROOF_Z), m["trim"])

# --- 5. Interior Shopfront: One Low OTC Shelf Run, Clear Till & Prescription Pickup Counter.
# A) One modest low OTC shelf run (x in [-2.15, -1.61], z in [+0.65, +2.35], height 1.16 m):
# Leaves 4.715 m wide straight accessible route to counter and 1.65 m west browse aisle.
SH_XM, SH_ZM = -1.88, 1.50
SH_W, SH_L, SH_H = 0.54, 1.70, 1.16
b.box((SH_XM, 0.06, SH_ZM), (SH_W, 0.12, SH_L), m["alu"])              # recessed kick plinth
b.box((SH_XM, SH_H / 2, SH_ZM), (0.05, SH_H, SH_L - 0.04), m["shelf"]) # central spine board
for sz in (-SH_L / 2 + 0.03, SH_L / 2 - 0.03):
    b.box((SH_XM, SH_H / 2, SH_ZM + sz), (SH_W, SH_H, 0.04), m["timber"])
for sy in (0.13, 0.48, 0.82, 1.14):
    sw = SH_W - 0.06 if sy > 0.9 else SH_W
    b.box((SH_XM, sy, SH_ZM), (sw, 0.03, SH_L - 0.06), m["shelf"])

# Simple grouped OTC medicine boxes/bottles on the two lower tiers (economical, no tiny clutter).
OTC_ROLES = ("upvc", "tin_blue", "tin_green", "amber")
for tier_i, sy in enumerate((0.145, 0.495, 0.835)):
    for side_x in (-0.14, 0.14):
        for bi, dz in enumerate((-0.56, -0.18, 0.20, 0.56)):
            rmat = m[OTC_ROLES[(tier_i + bi + (1 if side_x > 0 else 0)) % 4]]
            bh = 0.18 if (bi + tier_i) % 2 == 0 else 0.14
            b.box((SH_XM + side_x, sy + bh / 2, SH_ZM + dz), (0.16, bh, 0.24), rmat)
b.hit((SH_XM, SH_H / 2, SH_ZM), (SH_W, SH_H, SH_L))                    # 1 box collider

# B) Main Dispensary Counter (x in [-1.78, +2.30], front at z = -0.65, body z in [-1.30, -0.65]):
# Split into West Prescription Pickup Counter (lowered accessible 0.88 m deck) & East Clear Till (0.96 m).
# 1) Prescription Pickup section (x in [-1.78, +0.20], width 1.98 m):
PX_M, PW_C = -0.79, 1.98
b.box((PX_M, 0.42, -0.975), (PW_C, 0.84, 0.61), m["counter"])
b.box((PX_M, 0.06, -0.66), (PW_C, 0.12, 0.03), m["dark"])
b.box((PX_M, 0.86, -0.965), (PW_C + 0.02, 0.04, 0.66), m["upvc"])      # clean white pickup deck
# Pickup tray with two folded paper prescription bags ready for shift workers + low glass screen.
b.box((-0.80, 0.89, -0.88), (0.56, 0.02, 0.34), m["alu"])              # pickup mat
for bx, bw in ((-0.94, 0.15), (-0.68, 0.14)):
    b.box((bx, 0.99, -0.90), (bw, 0.18, 0.11), m["sack"])              # folded Rx paper bag
    b.box((bx, 1.05, -0.842), (0.09, 0.06, 0.008), m["upvc"])          # stapled white Rx slip
# Modest framed glass dispensary screen set back at z = -1.24 with open pass-under slot.
for sx in (-1.68, 0.10):
    b.box((sx, 1.16, -1.24), (0.04, 0.56, 0.04), m["alu"])
b.box((PX_M, 1.43, -1.24), (1.82, 0.04, 0.04), m["alu"])
b.box((PX_M, 1.24, -1.24), (1.74, 0.34, 0.02), m["glass"])             # leaves 0.19 m hand-pass

# 2) Clear Till / Checkout section (x in [+0.20, +2.30], width 2.10 m, top at y = 0.96 m):
TX_M, TW_C = 1.25, 2.10
b.box((TX_M, 0.46, -0.975), (TW_C, 0.92, 0.61), m["counter"])
b.box((TX_M, 0.06, -0.66), (TW_C, 0.12, 0.03), m["dark"])
b.box((TX_M, 0.94, -0.965), (TW_C + 0.02, 0.04, 0.66), m["timber"])
for fx in (-1.35, -0.45, 0.55, 1.45, 2.25):
    b.box((fx, 0.46, -0.665), (0.05, 0.72, 0.02), m["trim"])
# Clear till & customer tap-card pad at x = +1.15 (rest of counter surface kept completely clear).
b.box((1.15, 1.07, -1.04), (0.36, 0.22, 0.30), m["alu"])
b.box((1.15, 1.21, -1.08), (0.28, 0.14, 0.05), m["dark"])              # operator display
b.box((1.15, 1.21, -1.05), (0.24, 0.10, 0.015), m["tin_blue"])         # customer-facing total
b.box((0.72, 1.00, -0.82), (0.12, 0.08, 0.16), m["alu"])               # angled card tap pad
b.box((0.72, 1.045, -0.82), (0.09, 0.015, 0.11), m["tin_blue"])

# Single grouped collision box covering the entire 4.08 m counter assembly.
b.hit((0.265, 0.52, -0.965), (4.09, 1.04, 0.66))

# Modest back-wall dispensary prescription pigeonhole unit (x in [-1.70, +0.72], z in [-2.45, -2.17]):
# Leaves a clean 0.87 m working aisle behind the counter and clears STOCK_DOOR (x in [+0.91, +1.89]).
b.box((-0.49, 1.02, -2.31), (2.42, 2.04, 0.28), m["shelf"], solid=True)
for sy in (0.45, 0.90, 1.32, 1.72):
    b.box((-0.49, sy, -2.29), (2.34, 0.03, 0.26), m["timber"])
for bx in (-1.35, -0.85, -0.35, 0.15, 0.50):
    b.box((bx, 1.02, -2.185), (0.22, 0.20, 0.04), m["upvc"])           # alphabetized Rx bins
    b.box((bx, 1.44, -2.22), (0.16, 0.18, 0.14), m["amber"])           # stock bottles

# --- 6. Private Consultation Nook Beside the Counter (x in [-3.80, -1.85], z in [-2.45, -0.35]).
# Full-height acoustic east divider wall separating nook from pickup counter (x = -1.85, thick 0.14).
b.wall("z", -1.85, -2.45, -0.28, GF, m["upvc"], thick=0.14)
# Front privacy screen wall along z = -0.35 with open 1.06 x 2.26 m doorway (NOOK_DOOR at x = -2.48).
b.wall("x", -0.35, IW, -1.92, GF, m["upvc"],
       gaps=[(NOOK_DOOR[0], NOOK_DOOR[1], 0.0, NOOK_DOOR[2]),
             (-3.40, 0.58, 1.15, 2.15)],
       thick=0.14)
# Translucent upper privacy window in the -x front nook pier + doorway trim + open sliding leaf.
b.box((-3.40, 1.65, -0.35), (0.58, 1.00, 0.03), m["glass"])
b.box((-3.40, 1.14, -0.35), (0.62, 0.05, 0.16), m["trim"])
b.box((-3.40, 2.16, -0.35), (0.62, 0.05, 0.16), m["trim"])
for sx in (-1, 1):
    b.box((NOOK_DOOR[0] + sx * (NOOK_DOOR[1] / 2 + 0.035), NOOK_DOOR[2] / 2, -0.35),
          (0.07, NOOK_DOOR[2], 0.16), m["trim"])
b.box((NOOK_DOOR[0], NOOK_DOOR[2] + 0.035, -0.35),
      (NOOK_DOOR[1] + 0.14, 0.07, 0.16), m["trim"])
# Sliding timber privacy door leaf parked cleanly over the -x pier (x in [-3.78, -3.04]).
b.box((-3.41, 1.12, -0.255), (0.74, 2.20, 0.04), m["timber"])
b.box((-2.86, 2.33, -0.255), (1.84, 0.06, 0.05), m["alu"])             # overhead sliding track

# Modest consultation desk & tucked chair against west wall inside nook (leaves 1.46 m clear width).
b.box((-3.59, 0.74, -1.32), (0.42, 0.04, 1.04), m["timber"])
for sz in (-0.46, 0.46):
    b.box((-3.59, 0.36, -1.32 + sz), (0.38, 0.72, 0.05), m["trim"])
b.box((-3.56, 0.78, -1.18), (0.24, 0.04, 0.30), m["upvc"])             # consultation clipboard
b.box((-3.56, 0.44, -2.06), (0.40, 0.04, 0.40), m["counter"])          # tucked patient chair
b.box((-3.74, 0.66, -2.06), (0.04, 0.44, 0.38), m["timber"])
for sx in (-0.16, 0.16):
    for sz in (-0.16, 0.16):
        b.box((-3.56 + sx, 0.21, -2.06 + sz), (0.04, 0.42, 0.04), m["alu"])
b.hit((-3.58, 0.44, -1.56), (0.44, 0.88, 1.46))                        # 1 desk+chair collider

# --- 7. Separate Lockable Stock Room (x in [-3.80, +2.25], z in [-3.80, -2.45]).
# Full-height partition wall along z = -2.52 (with 0.98 x 2.22 m STOCK_DOOR) and east wall x = +2.18.
# Note: east passage x in [+2.25, +3.80] remains 1.55 m clear all the way to BACK_DOOR!
b.wall("x", -2.52, IW, 2.25, GF, m["boards"],
       gaps=[(STOCK_DOOR[0], STOCK_DOOR[1], 0.0, STOCK_DOOR[2])], thick=0.14)
b.wall("z", 2.18, IN, -2.59, GF, m["boards"], thick=0.14)

# Heavy reinforced lockable stock-room door frame, strike guard & pinned-open steel-clad door leaf.
for sx in (-1, 1):
    b.box((STOCK_DOOR[0] + sx * (STOCK_DOOR[1] / 2 + 0.04), STOCK_DOOR[2] / 2, -2.52),
          (0.08, STOCK_DOOR[2], 0.18), m["alu"])
b.box((STOCK_DOOR[0], STOCK_DOOR[2] + 0.04, -2.52),
      (STOCK_DOOR[1] + 0.16, 0.08, 0.18), m["alu"])
b.box((STOCK_DOOR[0] - STOCK_DOOR[1] / 2 - 0.004, 1.06, -2.52),
      (0.008, 0.24, 0.10), m["steel"])                                 # heavy steel strike plate
# Pinned-open lockable door leaf swung 90 deg flat against the +x inside stock-room wall (x = +2.06):
# Shows reinforced steel door skin, deadbolt cylinder and mechanical pushbutton cipher lock box.
b.box((2.06, 1.09, -3.08), (0.045, 2.16, 0.90), m["galv"])
b.box((2.03, 1.04, -3.44), (0.03, 0.16, 0.08), m["alu"])               # pushbutton cipher lock
b.box((2.03, 1.22, -3.44), (0.025, 0.06, 0.06), m["steel"])            # deadbolt thumbturn/cylinder

# Sparse, purposeful stock-room storage: one 3-tier bulk carton rack & wall-mounted locked safe.
for lx in (-3.60, -2.55, -1.50):
    for lz in (-3.72, -3.26):
        b.box((lx, 0.82, lz), (0.04, 1.64, 0.04), m["alu"])
for sy in (0.12, 0.64, 1.16, 1.62):
    b.box((-2.55, sy, -3.49), (2.16, 0.03, 0.50), m["shelf"])
for cx, cy, cw in ((-3.15, 0.28, 0.44), (-2.55, 0.28, 0.48), (-1.95, 0.80, 0.42), (-2.95, 0.80, 0.46)):
    b.box((cx, cy, -3.49), (cw, 0.28, 0.38), m["sack"])
b.hit((-2.55, 0.82, -3.49), (2.20, 1.64, 0.54))

# Wall-mounted locked steel controlled-medications cabinet (x = -0.55, y = 1.18, z = -3.66).
b.box((-0.55, 1.18, -3.66), (0.68, 0.76, 0.26), m["steel"], solid=True)
b.box((-0.55, 1.18, -3.525), (0.015, 0.70, 0.01), m["alu"])            # double-door seam
b.box((-0.46, 1.18, -3.52), (0.06, 0.12, 0.02), m["dark"])             # dual-key lock escutcheon

# --- 8. Practical ceiling light fixtures matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, GF - 0.02, lz), (0.26, 0.04, 1.10), m["upvc"])
    for dx in (-0.06, 0.06):
        b.box((lx + dx, ly, lz), (0.05, 0.035, 1.04), m["lamp"])

b.done(
    "Tolvermill independent pharmacy: 8.0 x 8.0 m one-storey converted timber shop with front "
    "gable roof (side eaves 0.20 m), older west timber display window and blank sign frieze, "
    "newer east level-threshold accessible entrance (1.52 x 2.32 m) under a 0.82 m canopy, "
    "rear staff door (1.08 x 2.25 m) and rear stock-room HVAC condenser (to z = -4.52 m). "
    "Inside: 4.66 m clear accessible route and turning space, unbaked waiting seat bay at "
    "(3.40, 0.00, 1.95) facing -x, one low 1.16 m OTC shelf run, clear till and lowered pickup "
    "counter (marks 1.95 m apart), private consultation nook beside counter, and separate "
    "lockable stock room. Zero at floor centre; front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 13), ("back", 205, 13)),
)
