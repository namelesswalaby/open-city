"""Damhead Upper Street walking-gear hire & outfitter shop (8.0 x 9.0 m stone shell on a
1.50 m foundation skirt; Open City small-town architecture 002, item 1). Lakeside hotel
guests hire boots, poles and waterproofs here and return muddy kit at a separate rear-west
opening beside a wash sink. Nothing named or lettered.

Run with:  python art/build.py damhead_outfitter

Measured verification (Python oc_game/oc_build harness; headless Blender/Godot untested here):
  seen bounds (x,y,z m):  [-4.2, -1.5, -5.04] .. [4.2, 4.815, 5.1]
  solid bounds (x,y,z m): [-4.2, -1.5, -5.04] .. [4.2, 4.78, 5.1]
  triangles: 2760 total (2280 seen, 480 solid-colonly)
  ground datum: Level ground (y=0.000 m) meets DOOR (+1.95,0,+4.50, 1.44x2.30m), REAR_DOOR (+1.85,0,-4.50, 1.36x2.28m) and MUD_RETURN_DOOR (-1.95,0,-4.50, 1.34x2.26m); 1.50m skirt absorbs slope drop.
  tested: 0 open edges, 0 winding errors, 0 solid overlaps, 0 hits on 0.70x1.80m player routes.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "siding": "#8e877a",      # local upland rubble stone
    "seam": "#6e685d",        # dark stone plinth & mortar courses
    "concrete": "#aba393",    # dressed gritstone quoins, lintels & sills
    "roof": "#3f464c",        # Welsh/upland dark roof slate
    "trim": "#3d5449",        # painted shopfront bay & door joinery
    "timber": "#6f5236",      # oak benches, counter top & boot cubbies
    "counter": "#4e6459",     # painted low rental counter front
    "floor": "#817b70",       # level interior flagstone floor
    "footing": "#696358",     # 1.50 m uphill foundation skirt
    "galv": "#8f979a",        # stainless boot-wash sink & flashings
    "steel": "#b7bfc2",       # taps, boot-sizer & hanging rails
    "iron": "#343739",        # guttering, brackets & hardware
    "glass": "#263338",       # bay & window glazing
    "dark": "#1a1918",        # recessed kicks & sink drain
    "tin_green": "#496b4c",   # hire waterproof jackets & rucksacks
    "tin_blue": "#3b6487",    # rain shells & tap reader
    "tin_yellow": "#c89642",  # high-vis hill packs
    "barrel": "#5a3f28",      # waxed leather walking boots
    "lamp": "#f2ebd6",        # warm interior shop pendants
}

oc.reset()
SHINY = ("glass", "roof", "galv", "steel", "iron", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.88) for role, c in COLOURS.items()}
b = Build("damhead_outfitter")

WX, WZ = 8.0, 9.0
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.34
GF = 3.00
EAVES = 3.45
RISE = 1.25
SLOPE = RISE / (WZ / 2)
Y_RIDGE = EAVES + RISE

DOOR = (1.95, 1.44, 2.30)               # front customer entrance at z = +4.50
REAR_DOOR = (1.85, 1.36, 2.28)          # clean rear aisle exit at z = -4.50
MUD_RETURN_DOOR = (-1.95, 1.34, 2.26)   # separate muddy return opening at z = -4.50
BAY_OPEN = (-1.85, 2.50, 0.0, 2.40)     # interior walk-in opening to glazed front bay

RENTAL_COUNTER_POS = (-0.60, 0.00, 0.55)
BOOT_FIT_POS = (-2.55, 0.00, 1.95)
PACK_RAIL_POS = (2.50, 0.00, 1.10)
WASH_SINK_POS = (-2.35, 0.00, -3.35)
FITTING_BENCH_POS = (-1.85, 0.00, 3.65) # unbaked 1.70 x 0.88 x 0.59 m seat reserve (faces -z)

LIGHTS = (
    (-1.85, 2.82, 2.45),
    (1.85, 2.82, 2.15),
    (-0.55, 2.82, -0.45),
    (-1.95, 2.82, -3.10),
)

# --- 1. Continuous 1.50 m stone foundation skirt (y = -1.50..0.00 m) & level flagstone floor.
b.box((0.0, -0.75, 0.0), (WX + 0.20, 1.50, WZ + 0.20), m["footing"], solid=True,
      faces={"top": m["floor"]})
for sz in (-1, 1):
    b.box((0.0, -0.06, sz * (S + 0.06)), (WX + 0.22, 0.12, 0.10), m["concrete"])
for sx in (-1, 1):
    b.box((sx * (E + 0.06), -0.06, 0.0), (0.10, 0.12, WZ + 0.04), m["concrete"])

IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x: -3.66..+3.66, z: -4.16..+4.16
for dx, dw, dz in ((DOOR[0], DOOR[1], S - 0.14),
                   (REAR_DOOR[0], REAR_DOOR[1], N + 0.14),
                   (MUD_RETURN_DOOR[0], MUD_RETURN_DOOR[1], N + 0.14)):
    b.box((dx, 0.002, dz), (dw, 0.004, 0.40), m["concrete"])
# Slatted timber duckboard mat flush inside the muddy return threshold (4 mm visual relief).
b.box((MUD_RETURN_DOOR[0], 0.003, IN + 0.42), (1.26, 0.006, 0.72), m["timber"])

# --- 2. Thick local stone walls (T = 0.34 m) with physical openings & quoins.
front_gaps = [(DOOR[0], DOOR[1], 0.0, DOOR[2]), BAY_OPEN]
back_gaps = [
    (REAR_DOOR[0], REAR_DOOR[1], 0.0, REAR_DOOR[2]),
    (MUD_RETURN_DOOR[0], MUD_RETURN_DOOR[1], 0.0, MUD_RETURN_DOOR[2]),
]
west_gaps = [(1.95, 1.15, 1.56, 2.32), (-3.35, 1.05, 1.28, 2.26)]
east_gaps = [(2.65, 1.10, 1.05, 2.26), (-1.65, 1.10, 1.05, 2.26)]

b.wall("x", S - T / 2, W, E, EAVES, m["siding"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=back_gaps, thick=T)
b.wall("z", W + T / 2, N + T, S - T, EAVES, m["siding"], gaps=west_gaps, thick=T)
b.wall("z", E - T / 2, N + T, S - T, EAVES, m["siding"], gaps=east_gaps, thick=T)
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["upvc"] if "upvc" in m else m["concrete"], solid=True)

for cx, sx in ((W, -1), (E, 1)):
    for cz, sz in ((N, -1), (S, 1)):
        for qi, qy in enumerate((0.24, 0.72, 1.20, 1.68, 2.16, 2.64, 3.12)):
            qx = 0.40 if qi % 2 == 0 else 0.24
            qz = 0.24 if qi % 2 == 0 else 0.40
            b.box((cx - sx * (qx / 2 - 0.015), qy, cz - sz * (qz / 2 - 0.015)),
                  (qx, 0.36, qz), m["concrete"])

# --- 3. Projecting Glazed Timber Bay (+Z, projects 0.58 m <= 1.00 m), Doors & Deep Windows.
BX_M, BW_O, BZ_F = -1.85, 2.66, S + 0.56
# Corbelled stone base & low display deck under the glazed timber bay (x: -3.18..-0.52).
b.box((BX_M, 0.28, (S + BZ_F) / 2), (BW_O, 0.56, BZ_F - S), m["seam"], solid=True)
b.box((BX_M, 0.58, (S + BZ_F + 0.02) / 2), (BW_O + 0.08, 0.05, BZ_F - S + 0.04), m["concrete"])
b.box((BX_M, 0.615, (S + BZ_F - 0.04) / 2), (BW_O - 0.12, 0.03, BZ_F - S - 0.06), m["timber"])
# Timber bay corner posts, mullions, glazing & leaded/slate bay hip roof.
for sx in (-1, 1):
    px = BX_M + sx * (BW_O / 2 - 0.05)
    b.box((px, 1.50, BZ_F - 0.05), (0.10, 1.80, 0.10), m["trim"], solid=True)
    b.box((px, 1.50, (S + BZ_F - 0.05) / 2), (0.04, 1.76, BZ_F - S - 0.10), m["glass"])
b.box((BX_M, 1.50, BZ_F - 0.03), (BW_O - 0.16, 1.76, 0.035), m["glass"])
for dx in (-0.44, 0.44):
    b.box((BX_M + dx, 1.50, BZ_F - 0.03), (0.05, 1.78, 0.06), m["trim"])
b.box((BX_M, 2.42, (S + BZ_F) / 2 + 0.01), (BW_O + 0.10, 0.08, BZ_F - S + 0.02), m["trim"])
b.slab(
    [(BX_M - BW_O / 2 - 0.06, BZ_F + 0.02), (BX_M + BW_O / 2 + 0.06, BZ_F + 0.02),
     (BX_M + BW_O / 2 + 0.06, S), (BX_M - BW_O / 2 - 0.06, S)],
    2.46, 2.70, m["roof"], solid=True,
    bottom_y=[2.46, 2.46, 2.64, 2.64],
    top_y=[2.52, 2.52, 2.70, 2.70],
)
# Display gear inside the glazed bay deck (folded jackets, coiled rope, pair of walking poles).
for gx, gmat in ((-2.60, m["tin_green"]), (-2.05, m["tin_yellow"]), (-1.50, m["tin_blue"])):
    b.box((gx, 0.69, S + 0.26), (0.36, 0.12, 0.28), gmat)
for px in (-1.02, -0.92):
    b.beam((px, 0.64, S + 0.34), (px - 0.06, 1.62, S + 0.14), 0.025, 0.025, m["steel"])

# Deep-set side stone windows (glass recessed 0.24 m into 0.34 m stone wall).
def stone_win_z(x_face, out_dir, mid_z, w, sill, head):
    h, ym = head - sill, (sill + head) / 2
    gx = x_face - out_dir * 0.24
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((gx, ym, mid_z), (0.05, h, 0.04), m["trim"])
    b.box((x_face + out_dir * 0.015, head + 0.10, mid_z), (0.05, 0.20, w + 0.24), m["concrete"])
    b.box((x_face - out_dir * 0.07, sill - 0.04, mid_z), (0.22, 0.08, w + 0.14), m["concrete"])

for wz, ww, ws, wh in west_gaps:
    stone_win_z(W, -1, wz, ww, ws, wh)
for ez, ew, es, eh in east_gaps:
    stone_win_z(E, 1, ez, ew, es, eh)

# Front customer door, clean rear door & muddy return opening (lintels, open leaves & slate hoods).
b.box((DOOR[0], DOOR[2] + 0.12, S + 0.015), (DOOR[1] + 0.34, 0.24, 0.06), m["concrete"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.50, 1.13, S + 0.045), (0.86, 2.22, 0.045), m["trim"])
b.box((DOOR[0] + DOOR[1] / 2 + 0.50, 1.35, S + 0.045), (0.64, 1.32, 0.052), m["glass"])
b.slab(
    [(DOOR[0] - 0.94, S + 0.60), (DOOR[0] + 0.94, S + 0.60),
     (DOOR[0] + 0.94, S), (DOOR[0] - 0.94, S)],
    2.48, 2.72, m["roof"], solid=True,
    bottom_y=[2.48, 2.48, 2.66, 2.66],
    top_y=[2.54, 2.54, 2.72, 2.72],
)
b.box((0.05, 2.96, S + 0.025), (6.10, 0.34, 0.04), m["trim"])          # blank timber fascia

for rdoor, leaf_off, lmat in ((REAR_DOOR, 0.52, m["trim"]), (MUD_RETURN_DOOR, -0.52, m["galv"])):
    rx, rw, rh = rdoor
    b.box((rx, rh + 0.11, N - 0.015), (rw + 0.30, 0.22, 0.06), m["concrete"])
    lx = rx + (rw / 2 + abs(leaf_off)) * (1 if leaf_off > 0 else -1)
    b.box((lx, 1.10, N - 0.045), (0.86, 2.16, 0.045), lmat)
    b.slab(
        [(rx - 0.82, N), (rx + 0.82, N), (rx + 0.82, N - 0.54), (rx - 0.82, N - 0.54)],
        2.40, 2.62, m["roof"], solid=True,
        bottom_y=[2.56, 2.56, 2.40, 2.40],
        top_y=[2.62, 2.62, 2.46, 2.46],
    )

# --- 4. Side-Gable Slate Roof (ridge="x", side eaves 0.20 m <= 0.25 m).
b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=False)
ROOF_X, ROOF_Z = WX / 2 + 0.20, WZ / 2 + 0.22
Y_EAVE = Y_RIDGE - SLOPE * ROOF_Z
R_THICK = 0.08
b.slab([(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z), (ROOF_X, 0.0), (-ROOF_X, 0.0)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_EAVE, Y_EAVE, Y_RIDGE, Y_RIDGE],
       top_y=[Y_EAVE + R_THICK, Y_EAVE + R_THICK, Y_RIDGE + R_THICK, Y_RIDGE + R_THICK])
b.slab([(-ROOF_X, 0.0), (ROOF_X, 0.0), (ROOF_X, -ROOF_Z), (-ROOF_X, -ROOF_Z)],
       Y_EAVE, Y_RIDGE + R_THICK, m["roof"], solid=True,
       bottom_y=[Y_RIDGE, Y_RIDGE, Y_EAVE, Y_EAVE],
       top_y=[Y_RIDGE + R_THICK, Y_RIDGE + R_THICK, Y_EAVE + R_THICK, Y_EAVE + R_THICK])
b.box((0.0, Y_RIDGE + R_THICK + 0.015, 0.0), (2 * ROOF_X, 0.04, 0.18), m["concrete"])

# --- 5. Interior: Boot Fitting Area, Low Rental Counter, Clean Rear Aisle & Muddy Wash Zone.
# A) West Boot Fitting Cubbies (x in [-3.64, -3.14], z in [+0.75, +3.05], below 1.56 m sill):
b.box((-3.39, 0.74, 1.90), (0.48, 1.48, 2.28), m["timber"])
for sy in (0.34, 0.72, 1.10):
    b.box((-3.37, sy, 1.90), (0.46, 0.03, 2.22), m["floor"])
    for bz in (1.05, 1.48, 1.90, 2.32, 2.74):
        b.box((-3.34, sy + 0.11, bz), (0.26, 0.18, 0.22), m["barrel"])  # paired walking boots
# Metal Brannock foot-measuring gauge resting on a low fitting mat beside cubbies.
b.box((-3.24, 0.03, 0.92), (0.20, 0.05, 0.36), m["steel"])
b.hit((-3.39, 0.74, 1.90), (0.50, 1.48, 2.30))

# B) East Waterproof Jacket & Daypack Hire Rails (x in [+3.10, +3.64], z in [-0.45, +2.35]):
b.box((3.37, 1.72, 0.95), (0.04, 0.04, 2.74), m["steel"])
for rz in (-0.38, 0.95, 2.28):
    b.box((3.51, 1.72, rz), (0.28, 0.04, 0.04), m["iron"])
for jz, jmat in ((-0.10, m["tin_green"]), (0.32, m["tin_blue"]), (0.74, m["tin_green"]),
                 (1.18, m["tin_yellow"]), (1.60, m["tin_blue"]), (2.02, m["tin_green"])):
    b.box((3.37, 1.24, jz), (0.42, 0.84, 0.24), jmat)
b.box((3.37, 0.26, 0.95), (0.48, 0.04, 2.70), m["timber"])               # low rucksack plinth
for pz, pmat in ((0.10, m["tin_yellow"]), (0.95, m["tin_green"]), (1.80, m["tin_blue"])):
    b.box((3.37, 0.48, pz), (0.36, 0.40, 0.34), pmat)
b.hit((3.37, 0.90, 0.95), (0.52, 1.80, 2.78))

# C) Low Rental Counter (y = 0.86 m top; x in [-1.65, +0.45], z in [-0.75, -0.11]):
# Leaves a straight 2.65 m-wide clean eastern aisle (x in [+0.45, +3.10]) from DOOR to REAR_DOOR!
b.box((-0.60, 0.41, -0.43), (2.08, 0.82, 0.60), m["counter"])
b.box((-0.60, 0.84, -0.43), (2.12, 0.04, 0.64), m["timber"])
b.box((0.08, 0.93, -0.46), (0.30, 0.14, 0.24), m["iron"])                # rental till
b.box((-0.24, 0.89, -0.32), (0.12, 0.06, 0.14), m["tin_blue"])           # contactless deposit pad
b.box((-1.15, 0.88, -0.42), (0.54, 0.04, 0.36), m["concrete"])           # laminated reservoir map
b.hit((-0.60, 0.44, -0.43), (2.12, 0.88, 0.64))

# D) Muddy Return Wash Sink & Draining Rack beside MUD_RETURN_DOOR (rear-west corner):
# Low tiled splash dwarf-wall (x = -0.82, y = 0..1.18 m, z in [-4.14, -2.50]) keeps mud off clean aisle!
b.box((-0.82, 0.59, -3.32), (0.14, 1.18, 1.64), m["concrete"], solid=True)
# Deep commercial stainless wash trough & high hose tap (x in [-3.64, -2.96], z in [-4.05, -2.75]):
b.box((-3.30, 0.42, -3.40), (0.64, 0.84, 1.26), m["galv"])
b.box((-3.26, 0.86, -3.40), (0.52, 0.06, 1.10), m["dark"])               # deep wash basin
b.box((-3.56, 1.12, -3.40), (0.06, 0.46, 0.06), m["steel"])              # gooseneck hose tap
b.box((-3.40, 1.32, -3.40), (0.28, 0.05, 0.05), m["steel"])
# Slatted galvanized wet-boot draining rack immediately north of sink (z in [-2.65, -1.45]):
b.box((-3.36, 0.62, -2.05), (0.52, 1.24, 1.16), m["galv"], seen=False)
for lx in (-3.58, -3.14):
    for lz in (-2.58, -1.52):
        b.box((lx, 0.62, lz), (0.04, 1.24, 0.04), m["iron"])
for sy in (0.24, 0.62, 1.00):
    b.box((-3.36, sy, -2.05), (0.48, 0.03, 1.12), m["galv"])
    for bz in (-2.35, -1.95, -1.65):
        b.box((-3.34, sy + 0.10, bz), (0.24, 0.16, 0.18), m["barrel"])
b.hit((-3.30, 0.64, -2.76), (0.68, 1.28, 2.62))                          # 1 sink+rack collider

# --- 6. Practical pendant lamps matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.05, 0.18), (ly + 0.05, 0.05)], 10, m["trim"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.05, 0.08), m["lamp"])

b.done(
    "Damhead walking-gear outfitter: 8.0 x 9.0 m stone shop on a 1.50 m foundation skirt, "
    "glazed front-west timber bay (0.56 m), 1.44 x 2.30 m front customer door, boot fitting "
    "area with reserved seat at (-1.85, 0.00, 3.65), low 0.86 m rental counter, straight "
    "clean aisle to 1.36 x 2.28 m rear door, and separate 1.34 x 2.26 m muddy return opening "
    "beside a stainless boot-wash sink. Zero at floor centre; front +z. Solid: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
