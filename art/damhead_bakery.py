"""Damhead's historic Upper Street stone bakehouse, surviving above the 1913 flooding of
Lower Street (START_HERE.md, item 2). Serves uphill village residents and packs early
bread and pastry orders for the lakeside hotels below. Nothing named or lettered.

Run with:  python art/build.py damhead_bakery
Writes mods/base/models/damhead_bakery.glb and its record to art/data/.

A narrow 7.0 x 9.0 m upland rubble-stone bakehouse (0.36 m thick stone walls for deep
masonry reveals, dressed gritstone quoins, lintels and sills) set on a continuous 1.50 m
deep stone foundation skirt (y = -1.50 .. 0.00 m) for fitting Damhead's steep Upper Street
slope while keeping the entire shop and bakehouse floor level at y = 0.000 m. The pitched
slate roof steps up from the front shop ridge (y = 4.92 m) to a taller rear bakehouse roof
bay (y = 5.36 m) crowned by one heavy stone oven chimney stack on the rear-west gable.

The street front (+z) features an east customer doorway (1.42 x 2.30 m clear) with a worn
dished gritstone threshold sill and shallow slate bracketed hood, beside a deep-set west
shop window displaying morning loaves on stepped oak racks. The rear (-z) east side has a
covered flour delivery entrance (1.28 x 2.26 m clear) beneath a slate canopy on timber
brackets, opening onto a straight, unobstructed route past stacked flour sacks to the
long timber preparation bench, peel rack and substantial stone-and-firebrick deck oven,
connected forward into one real 1.04 m working aisle behind the bread counter and wire
cooling racks.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south; the street front to
+z. Zero on the ground at level shop-floor threshold, centred on the 7.0 x 9.0 m shell.

Roles: "stone", "stone_dark", "quoin", "sill_worn", "slate", "brick", "iron", "galv",
"glass", "dark", "flagstone", "timber", "counter", "flour", "crust", "crumb", "crate",
"lamp".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {
    "stone": "#8d8679",
    "stone_dark": "#6d675c",
    "quoin": "#a79f8f",
    "sill_worn": "#b7b0a0",
    "slate": "#3f464c",
    "brick": "#874839",
    "iron": "#343739",
    "galv": "#8b9295",
    "glass": "#253136",
    "dark": "#191817",
    "flagstone": "#7b756b",
    "timber": "#6f5135",
    "counter": "#5c432c",
    "flour": "#e6dfd0",
    "crust": "#b87a3d",
    "crumb": "#dfc38f",
    "crate": "#485d52",
    "lamp": "#f2ead4",
}

oc.reset()
SHINY = ("glass", "slate", "iron", "galv", "lamp")
m = {role: oc.mat(role, c, rough=0.38 if role in SHINY else 0.90) for role, c in COLOURS.items()}
b = Build("damhead_bakery")

WX, WZ = 7.0, 9.0                   # 7.0 m frontage along x, 9.0 m depth along z
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.36                            # thick local stone walls for deep 0.36 m reveals
GF = 3.05                           # interior ceiling height
EAVES_F = 3.55                      # front shop stone wall-plate height (z: -0.90..+4.50)
RISE_F = 1.30                       # front slate roof rise (ridge underside 4.85 m)
EAVES_R = 3.92                      # stepped-up rear bakehouse eaves (z: -4.50..-0.90)
RISE_R = 1.36                       # rear slate roof rise (ridge underside 5.28 m)
Z_STEP = -0.90                      # roof step-up line over the oven & bakehouse zone

# Walkable doorways (open on both seen and solid-colonly meshes, zero glass across openings):
DOOR = (1.55, 1.42, 2.30)           # front customer doorway at z = +4.50
DELIVERY_DOOR = (1.75, 1.28, 2.26)  # rear covered flour delivery entrance at z = -4.50

# Interaction marks (all >= 0.90 m apart; checked with 0.70 m x 1.80 m player capsule):
COUNTER_FRONT = (-0.55, 0.00, 1.95) # customer side of bread counter, faces -z (0, 0, -1)
PACK_FRONT = (0.55, 0.00, 1.95)     # hotel order crate/till end of counter, faces -z
AISLE_MARK = (-0.55, 0.00, 0.25)    # baker's working aisle behind counter, faces +z
OVEN_FRONT = (-0.85, 0.00, -1.90)   # baker's peel position at oven mouth, faces -z
PREP_BENCH_POS = (1.45, 0.00, -1.55)# dough shaping & hotel crate prep bench, faces +x

LIGHTS = (
    (0.35, 2.84, 2.85),             # front customer shop & deep-set bread display window
    (-0.55, 2.84, 0.20),            # baker's working aisle & bread cooling racks
    (0.35, 2.84, -2.15),            # oven mouth, flour delivery route & prep bench
)

# --- 1. Continuous 1.50 m stone foundation skirt (y = -1.50..0.00 m) & level flagstone floor.
# Slightly battered plinth skirt (0.10 m margin) for slope fitting on Upper Street; top flush y = 0.
SKIRT_W, SKIRT_D = WX + 0.20, WZ + 0.20
b.box((0.0, -0.75, 0.0), (SKIRT_W, 1.50, SKIRT_D), m["stone_dark"], solid=True,
      faces={"top": m["flagstone"]})
# Dressed stone plinth water-table chamfer band just below y = 0.00 along all four sides.
for sz in (-1, 1):
    b.box((0.0, -0.06, sz * (WZ / 2 + 0.06)), (SKIRT_W + 0.02, 0.12, 0.10), m["quoin"])
for sx in (-1, 1):
    b.box((sx * (WX / 2 + 0.06), -0.06, 0.0), (0.10, 0.12, WZ + 0.04), m["quoin"])

# Worn, dished gritstone threshold sills set flush at y = 0.000 m in front & delivery doorways:
# Two outer horn blocks + slightly worn central tread plate (max 4 mm relief, zero trip lip).
for sx in (-1, 1):
    b.box((DOOR[0] + sx * 0.56, 0.003, S - 0.14), (0.30, 0.006, 0.44), m["quoin"])
b.box((DOOR[0], 0.0015, S - 0.14), (0.82, 0.003, 0.44), m["sill_worn"])
b.box((DELIVERY_DOOR[0], 0.002, N + 0.14), (DELIVERY_DOOR[1], 0.004, 0.44), m["sill_worn"])

# Interior flagstone joint grid on the level y = 0.000 shop & bakehouse floor (seen only).
IW, IE, IN, IS = W + T, E - T, N + T, S - T     # x: -3.14..+3.14, z: -4.14..+4.14
for ix in (-2.05, -0.95, 0.15, 1.25, 2.35):
    b.box((ix, 0.002, 0.0), (0.016, 0.003, WZ - 2 * T - 0.08), m["stone_dark"])
for iz in (-3.10, -1.90, -0.70, 0.50, 1.70, 2.90):
    b.box((0.0, 0.002, iz), (WX - 2 * T - 0.08, 0.003, 0.016), m["stone_dark"])

# --- 2. Thick local rubble-stone walls (T = 0.36 m) creating deep 0.36 m window/door reveals.
SHOP_WIN = (-1.15, 2.36, 0.76, 2.28)            # deep-set front shop display window
front_gaps = [
    (DOOR[0], DOOR[1], 0.0, DOOR[2]),
    SHOP_WIN,
]
back_gaps = [
    (DELIVERY_DOOR[0], DELIVERY_DOOR[1], 0.0, DELIVERY_DOOR[2]),
]
west_gaps_f = [(2.15, 1.05, 0.96, 2.18)]        # west shop & counter daylight window
west_gaps_r = [(-1.85, 0.96, 1.18, 2.22)]       # west oven-front daylight window
east_gaps_f = [(2.55, 0.96, 1.02, 2.18)]        # east customer lobby window
east_gaps_r = [(-2.10, 1.16, 1.12, 2.22)]       # east preparation-bench window

# Front wall (+z, height EAVES_F = 3.55 m) & Rear wall (-z, stepped height EAVES_R = 3.92 m).
b.wall("x", S - T / 2, W, E, EAVES_F, m["stone"], gaps=front_gaps, thick=T)
b.wall("x", N + T / 2, W, E, EAVES_R, m["stone"], gaps=back_gaps, thick=T)

# Side walls split at Z_STEP = -0.90 so the rear bakehouse masonry steps cleanly up to 3.92 m.
b.wall("z", W + T / 2, Z_STEP, S - T, EAVES_F, m["stone"], gaps=west_gaps_f, thick=T)
b.wall("z", W + T / 2, N + T, Z_STEP, EAVES_R, m["stone"], gaps=west_gaps_r, thick=T)
b.wall("z", E - T / 2, Z_STEP, S - T, EAVES_F, m["stone"], gaps=east_gaps_f, thick=T)
b.wall("z", E - T / 2, N + T, Z_STEP, EAVES_R, m["stone"], gaps=east_gaps_r, thick=T)

# Interior ceiling slab at y = GF (3.05 m, solid) + heavy exposed timber ceiling beams below.
b.box((0.0, GF + 0.08, 0.0), (WX - 2 * T, 0.16, WZ - 2 * T), m["flour"], solid=True)
for bz in (-2.75, -0.90, 0.95, 2.75):
    b.box((0.0, GF - 0.07, bz), (WX - 2 * T, 0.14, 0.16), m["timber"])

# Dressed gritstone alternating corner quoins, horizontal rubble string courses & deep lintels.
for cx, sx in ((W, -1), (E, 1)):
    for cz, sz in ((N, -1), (S, 1)):
        top_q = EAVES_F if sz > 0 else EAVES_R
        qi = 0
        qy = 0.22
        while qy < top_q - 0.18:
            ql_x = 0.44 if qi % 2 == 0 else 0.26
            ql_z = 0.26 if qi % 2 == 0 else 0.44
            b.box((cx - sx * (ql_x / 2 - 0.015), qy, cz - sz * (ql_z / 2 - 0.015)),
                  (ql_x, 0.36, ql_z), m["quoin"])
            qy += 0.42
            qi += 1

# Subtle coursed-rubble relief bands on side & front/rear elevations (no timber clapboards).
for ry in (0.62, 1.48, 2.42, 3.22):
    b.box((-0.95, ry, N - 0.008), (3.30, 0.025, 0.016), m["stone_dark"])
    for sx in (-1, 1):
        b.box((sx * (E + 0.008), ry, -3.55), (0.016, 0.025, 1.50), m["stone_dark"])
        b.box((sx * (E + 0.008), ry, 0.45), (0.016, 0.025, 1.50), m["stone_dark"])


# --- 3. Deep-Set Windows (glass recessed 0.26 m from outer stone face!), Lintels & Doorways.
def stone_window_z(x_face, out_dir, mid_z, w, sill, head):
    """Side window recessed deep inside the 0.36 m stone wall with gritstone lintel & sill."""
    h = head - sill
    ym = (sill + head) / 2
    gx = x_face - out_dir * 0.25                # 0.25 m deep exterior stone reveal!
    b.box((gx, ym, mid_z), (0.03, h, w), m["glass"])
    b.box((gx, ym, mid_z), (0.055, h, 0.045), m["iron"])
    b.box((gx, ym, mid_z), (0.055, 0.04, w), m["iron"])
    # Heavy dressed gritstone lintel block & weathered projecting stone sill.
    b.box((x_face + out_dir * 0.015, head + 0.11, mid_z), (0.06, 0.22, w + 0.28), m["quoin"])
    b.box((x_face - out_dir * 0.08, sill - 0.04, mid_z), (0.24, 0.08, w + 0.16), m["sill_worn"])


stone_window_z(W, -1, 2.15, 1.05, 0.96, 2.18)
stone_window_z(W, -1, -1.85, 0.96, 1.18, 2.22)
stone_window_z(E, 1, 2.55, 0.96, 1.02, 2.18)
stone_window_z(E, 1, -2.10, 1.16, 1.12, 2.22)

# Deep-set front shop window (SHOP_WIN: x = -1.15, w = 2.36 m, recessed 0.28 m into stone wall):
SW_X, SW_W, SW_S, SW_H = SHOP_WIN
SW_YM = (SW_S + SW_H) / 2
GZ_SHOP = S - 0.28                              # deep 0.28 m exterior stone reveal
b.box((SW_X, SW_YM, GZ_SHOP), (SW_W, SW_H - SW_S, 0.035), m["glass"])
for dx in (-SW_W / 6, SW_W / 6):
    b.box((SW_X + dx, SW_YM, GZ_SHOP), (0.05, SW_H - SW_S, 0.065), m["timber"])
b.box((SW_X, SW_S + 0.025, GZ_SHOP), (SW_W, 0.05, 0.07), m["timber"])
b.box((SW_X, SW_H - 0.025, GZ_SHOP), (SW_W, 0.05, 0.07), m["timber"])
# Deep worn exterior stone display sill (villagers rest baskets here) & dressed stone lintel.
b.box((SW_X, SW_S - 0.045, S - 0.11), (SW_W + 0.20, 0.09, 0.30), m["sill_worn"])
b.box((SW_X, SW_H + 0.13, S + 0.015), (SW_W + 0.34, 0.26, 0.06), m["quoin"])
# Unlettered dark slate fascia board mounted between window and door lintels.
b.box((0.20, 2.86, S + 0.025), (5.20, 0.34, 0.04), m["slate"])
b.box((0.20, 2.86, S + 0.015), (5.30, 0.42, 0.02), m["quoin"])

# Stepped oak bread display rack inside the deep front window bay (x: -2.25.. -0.05, z: 3.74..4.16):
b.box((SW_X, 0.78, S - T - 0.16), (SW_W - 0.08, 0.04, 0.36), m["timber"])
b.box((SW_X, 1.00, S - T - 0.08), (SW_W - 0.16, 0.035, 0.20), m["timber"])
for lx in (-2.00, -1.58, -1.15, -0.72, -0.30):
    b.box((lx, 0.87, S - T - 0.20), (0.28, 0.13, 0.18), m["crust"])     # crusty cob loaves
    b.box((lx, 1.08, S - T - 0.09), (0.24, 0.11, 0.14), m["crumb"])     # morning tin loaves
b.hit((SW_X, 0.56, S - T - 0.17), (SW_W - 0.06, 1.12, 0.34))

# Front customer doorway (DOOR at x = +1.55, z = +4.50, clear 1.42 x 2.30 m):
# Dressed gritstone jamb blocks, heavy stone lintel, pinned-open timber door & slate bracketed hood.
b.box((DOOR[0], DOOR[2] + 0.13, S + 0.015), (DOOR[1] + 0.36, 0.26, 0.06), m["quoin"])
for sx in (-1, 1):
    jx = DOOR[0] + sx * (DOOR[1] / 2 + 0.09)
    for jy in (0.38, 1.15, 1.92):
        b.box((jx, jy, S + 0.012), (0.18, 0.42, 0.05), m["quoin"])
# Heavy planked oak customer door pinned 180 deg open against the east exterior stone pier.
b.box((DOOR[0] + DOOR[1] / 2 + 0.54, 1.13, S + 0.045), (0.88, 2.22, 0.05), m["timber"])
for hy in (0.45, 1.82):
    b.box((DOOR[0] + DOOR[1] / 2 + 0.32, hy, S + 0.075), (0.38, 0.04, 0.02), m["iron"])
# Shallow slate customer rain hood on iron brackets (projects 0.58 m to z = +5.08).
b.slab(
    [(DOOR[0] - 0.94, S + 0.58), (DOOR[0] + 0.94, S + 0.58),
     (DOOR[0] + 0.94, S), (DOOR[0] - 0.94, S)],
    2.48, 2.74, m["slate"], solid=True,
    bottom_y=[2.48, 2.48, 2.67, 2.67],
    top_y=[2.54, 2.54, 2.74, 2.74],
)
for sx in (-1, 1):
    hx = DOOR[0] + sx * 0.80
    b.beam((hx, 2.22, S + 0.02), (hx, 2.49, S + 0.48), 0.05, 0.05, m["iron"])

# Covered rear flour delivery entrance (DELIVERY_DOOR at x = +1.75, z = -4.50, clear 1.28 x 2.26 m):
# Stone lintel, iron sack-trolley jamb guards, pinned-open split door & deep 1.05 m covered canopy!
b.box((DELIVERY_DOOR[0], DELIVERY_DOOR[2] + 0.13, N - 0.015),
      (DELIVERY_DOOR[1] + 0.36, 0.26, 0.06), m["quoin"])
for sx in (-1, 1):
    jx = DELIVERY_DOOR[0] + sx * (DELIVERY_DOOR[1] / 2 + 0.03)
    b.box((jx, 0.48, N + T / 2), (0.06, 0.96, T + 0.04), m["iron"])     # sack-barrow rub irons
# Pinned-open delivery door leaf folded flat outside against the central rear stone wall.
b.box((DELIVERY_DOOR[0] - DELIVERY_DOOR[1] / 2 - 0.56, 1.11, N - 0.045),
      (0.96, 2.18, 0.05), m["timber"])
# Covered flour-unloading canopy (width 2.36 m, projects 1.05 m to z = -5.55, clear drip 2.40 m).
DC_X0, DC_X1 = DELIVERY_DOOR[0] - 1.18, E - 0.04
DC_Z = N - 1.05
b.slab(
    [(DC_X0, N), (DC_X1, N), (DC_X1, DC_Z), (DC_X0, DC_Z)],
    2.40, 2.86, m["slate"], solid=True,
    bottom_y=[2.78, 2.78, 2.40, 2.40],
    top_y=[2.86, 2.86, 2.48, 2.48],
)
for bx in (DC_X0 + 0.14, DC_X1 - 0.14):
    b.box((bx, 2.24, N - 0.04), (0.10, 0.92, 0.08), m["timber"])
    b.beam((bx, 2.74, N - 0.04), (bx, 2.41, DC_Z + 0.10), 0.09, 0.10, m["timber"])
    b.beam((bx, 1.92, N - 0.04), (bx, 2.43, DC_Z + 0.24), 0.08, 0.09, m["timber"])
b.box(((DC_X0 + DC_X1) / 2, 2.88, N - 0.04), (0.20, 0.12, 0.08), m["iron"])  # delivery lamp
b.box(((DC_X0 + DC_X1) / 2, 2.86, N - 0.085), (0.14, 0.08, 0.02), m["lamp"])

# --- 4. Stepped Slate Roof & One Heavy Stone Oven Chimney Stack.
ROOF_X = WX / 2 + 0.20              # 3.70 m (0.20 m side overhang <= 0.25 m)
SLOPE_F = RISE_F / (WX / 2)
SLOPE_R = RISE_R / (WX / 2)
YF_RIDGE = EAVES_F + RISE_F         # 4.85 m front ridge underside
YR_RIDGE = EAVES_R + RISE_R         # 5.28 m rear stepped-up ridge underside
YF_EAVE = YF_RIDGE - SLOPE_F * ROOF_X
YR_EAVE = YR_RIDGE - SLOPE_R * ROOF_X
R_THICK = 0.08

# Stone gable triangles: front (+z) and rear (-z), plus stepped transition spandrel at Z_STEP.
GW_I = WX / 2 - 0.04
for z0, z1, ev, y_r, sl in (
    (S - T, S, EAVES_F, YF_RIDGE, SLOPE_F),
    (N, N + T, EAVES_R, YR_RIDGE, SLOPE_R),
):
    ye = y_r - sl * GW_I
    b.slab([(-GW_I, z1), (0.0, z1), (0.0, z0), (-GW_I, z0)],
           ev, y_r, m["stone"], solid=True,
           bottom_y=[ev, ev, ev, ev], top_y=[ye, y_r, y_r, ye])
    b.slab([(0.0, z1), (GW_I, z1), (GW_I, z0), (0.0, z0)],
           ev, y_r, m["stone"], solid=True,
           bottom_y=[ev, ev, ev, ev], top_y=[y_r, ye, ye, y_r])

# Stepped stone vertical spandrel bridging cleanly between lower front roof top & upper rear roof!
YF_TOP_EDGE = YF_RIDGE - SLOPE_F * IE + R_THICK
YF_TOP_MID = YF_RIDGE + R_THICK
YR_UND_EDGE = YR_RIDGE - SLOPE_R * IE
b.slab([(IW, Z_STEP), (0.0, Z_STEP), (0.0, Z_STEP - 0.24), (IW, Z_STEP - 0.24)],
       YF_TOP_EDGE, YR_RIDGE, m["stone"], solid=True,
       bottom_y=[YF_TOP_EDGE, YF_TOP_MID, YF_TOP_MID, YF_TOP_EDGE],
       top_y=[YR_UND_EDGE, YR_RIDGE, YR_RIDGE, YR_UND_EDGE])
b.slab([(0.0, Z_STEP), (IE, Z_STEP), (IE, Z_STEP - 0.24), (0.0, Z_STEP - 0.24)],
       YF_TOP_EDGE, YR_RIDGE, m["stone"], solid=True,
       bottom_y=[YF_TOP_MID, YF_TOP_EDGE, YF_TOP_EDGE, YF_TOP_MID],
       top_y=[YR_RIDGE, YR_UND_EDGE, YR_UND_EDGE, YR_RIDGE])

# Lower Front Slate Roof Bay (z: -0.90 .. +4.70):
ZF_0, ZF_1 = Z_STEP, S + 0.20
for x_a, x_b, ya, yb in ((-ROOF_X, 0.0, YF_EAVE, YF_RIDGE), (0.0, ROOF_X, YF_RIDGE, YF_EAVE)):
    b.slab([(x_a, ZF_1), (x_b, ZF_1), (x_b, ZF_0), (x_a, ZF_0)],
           min(ya, yb), max(ya, yb) + R_THICK, m["slate"], solid=True,
           bottom_y=[ya, yb, yb, ya],
           top_y=[ya + R_THICK, yb + R_THICK, yb + R_THICK, ya + R_THICK])
b.box((0.0, YF_RIDGE + R_THICK + 0.015, (ZF_0 + ZF_1) / 2),
      (0.20, 0.04, ZF_1 - ZF_0), m["quoin"])

# Stepped-Up Rear Bakehouse Slate Roof Bay (z: -4.70 .. -0.82, overlaps step cleanly above):
ZR_0, ZR_1 = N - 0.20, Z_STEP + 0.08
for x_a, x_b, ya, yb in ((-ROOF_X, 0.0, YR_EAVE, YR_RIDGE), (0.0, ROOF_X, YR_RIDGE, YR_EAVE)):
    b.slab([(x_a, ZR_1), (x_b, ZR_1), (x_b, ZR_0), (x_a, ZR_0)],
           min(ya, yb), max(ya, yb) + R_THICK, m["slate"], solid=True,
           bottom_y=[ya, yb, yb, ya],
           top_y=[ya + R_THICK, yb + R_THICK, yb + R_THICK, ya + R_THICK])
b.box((0.0, YR_RIDGE + R_THICK + 0.015, (ZR_0 + ZR_1) / 2),
      (0.20, 0.04, ZR_1 - ZR_0), m["quoin"])

# Dressed stone gable copings (front, step-up & rear) and cast-iron eaves gutters.
for vz, y_r, ye in ((ZF_1 - 0.04, YF_RIDGE, YF_EAVE),
                    (ZR_1 - 0.03, YR_RIDGE, YR_EAVE),
                    (ZR_0 + 0.04, YR_RIDGE, YR_EAVE)):
    for sx in (-1, 1):
        b.beam((0.0, y_r + R_THICK + 0.02, vz), (sx * ROOF_X, ye + R_THICK + 0.02, vz),
               0.07, 0.08, m["quoin"])
for sx in (-1, 1):
    b.box((sx * (ROOF_X + 0.03), YF_EAVE - 0.01, (Z_STEP + S) / 2),
          (0.06, 0.06, S - Z_STEP), m["iron"])
    b.box((sx * (ROOF_X + 0.03), YR_EAVE - 0.01, (N + Z_STEP) / 2),
          (0.06, 0.06, Z_STEP - N), m["iron"])

# One Heavy Stone Bakehouse Chimney Stack rising from the rear-west oven breast (x = -1.65, z = -3.45):
CH_X, CH_Z = -1.65, -3.45
CH_X0, CH_X1 = CH_X - 0.48, CH_X + 0.48
CH_Y0 = YR_RIDGE - SLOPE_R * abs(CH_X0) + R_THICK + 0.005
CH_Y1 = YR_RIDGE - SLOPE_R * abs(CH_X1) + R_THICK + 0.005
b.slab([(CH_X0, CH_Z + 0.48), (CH_X1, CH_Z + 0.48),
        (CH_X1, CH_Z - 0.48), (CH_X0, CH_Z - 0.48)],
       CH_Y0, 6.32, m["stone"], solid=True,
       bottom_y=[CH_Y0, CH_Y1, CH_Y1, CH_Y0],
       top_y=[6.32, 6.32, 6.32, 6.32])
b.slab([(CH_X0 - 0.06, CH_Z + 0.54), (CH_X1 + 0.06, CH_Z + 0.54),
        (CH_X1 + 0.06, CH_Z - 0.54), (CH_X0 - 0.06, CH_Z - 0.54)],
       CH_Y0 - 0.01, CH_Y1 + 0.07, m["galv"],
       bottom_y=[CH_Y0 - 0.01, CH_Y1 - 0.01, CH_Y1 - 0.01, CH_Y0 - 0.01],
       top_y=[CH_Y0 + 0.06, CH_Y1 + 0.06, CH_Y1 + 0.06, CH_Y0 + 0.06])
b.box((CH_X, 6.37, CH_Z), (1.08, 0.10, 1.08), m["quoin"])               # dressed stone oversailing cap
b.seen.lathe((CH_X, -CH_Z), [(6.42, 0.17), (6.62, 0.15), (6.65, 0.18)], 10, m["brick"])

# --- 5. Interior Bakehouse & Shop Layout (level at y = 0.000 m, checked for 0.70 m capsule).
# A) Bread Counter & Hotel Order Packing End (x in [-1.88, +1.05], z in [+0.76, +1.42]):
# Leaves 2.72 m deep customer floor in front and a wide 2.09 m east passage (x: +1.05..+3.14)!
C_X0, C_X1 = -1.88, 1.05
C_W = C_X1 - C_X0
C_XM = (C_X0 + C_X1) / 2
b.box((C_XM, 0.45, 1.09), (C_W, 0.90, 0.62), m["counter"])
b.box((C_XM, 0.06, 1.405), (C_W, 0.12, 0.03), m["dark"])
b.box((C_XM, 0.92, 1.09), (C_W + 0.04, 0.04, 0.66), m["timber"])
# Glazed pastry/bread sneeze case on west half (x: -1.76..-0.20) + cutting board, till & hotel crate.
b.box((-0.98, 1.14, 1.14), (1.52, 0.40, 0.48), m["glass"])
b.box((-0.98, 1.35, 1.14), (1.56, 0.03, 0.52), m["timber"])
b.box((-0.98, 1.12, 1.14), (1.46, 0.02, 0.40), m["timber"])
for lx in (-1.52, -1.16, -0.80, -0.44):
    b.box((lx, 1.00, 1.14), (0.24, 0.10, 0.26), m["crust"])
    b.box((lx, 1.18, 1.14), (0.22, 0.08, 0.22), m["crumb"])
# Cash register & stacked green hotel delivery bread crates at the east packing end (x = +0.55).
b.box((0.18, 1.04, 1.14), (0.34, 0.20, 0.28), m["iron"])                # till
b.box((0.68, 1.03, 1.10), (0.48, 0.18, 0.36), m["crate"])               # packed hotel order crate
for lx in (0.56, 0.80):
    b.box((lx, 1.14, 1.10), (0.18, 0.10, 0.28), m["crust"])
b.hit((C_XM, 0.56, 1.09), (C_W + 0.04, 1.12, 0.66))

# B) Bread Racks & ONE Real Working Aisle Behind the Counter:
# 1) West-wall timber bread rack (x in [-3.14, -2.66], z in [-0.30, +1.50]).
for sz in (-0.24, 0.60, 1.44):
    b.box((-2.90, 0.96, sz), (0.44, 1.92, 0.05), m["timber"])
for sy in (0.28, 0.68, 1.08, 1.48, 1.86):
    b.box((-2.90, sy, 0.60), (0.44, 0.035, 1.76), m["timber"])
    if sy < 1.80:
        for lz in (-0.02, 0.38, 0.80, 1.20):
            b.box((-2.88, sy + 0.08, lz), (0.30, 0.12, 0.28), m["crust"])
b.hit((-2.90, 0.96, 0.60), (0.48, 1.92, 1.80))

# 2) Two open baker's cooling racks standing at the back edge of the 1.04 m working aisle
#    (x in [-1.69, +0.41], z in [-0.74, -0.28] -> leaves z = -0.28..+0.76 = 1.04 m working aisle
#    behind counter, 0.97 m west pass-around, and 1.58 m peel floor before the oven!).
for rx in (-1.20, -0.08):
    for dx in (-0.46, 0.46):
        for dz in (-0.20, 0.20):
            b.box((rx + dx, 0.86, -0.51 + dz), (0.04, 1.72, 0.04), m["iron"])
    for sy in (0.26, 0.64, 1.02, 1.40, 1.70):
        b.box((rx, sy, -0.51), (0.96, 0.025, 0.44), m["galv"])
        if sy < 1.60:
            for lx in (-0.28, 0.0, 0.28):
                lmat = m["crust"] if int(sy * 10) % 2 == 0 else m["crumb"]
                b.box((rx + lx, sy + 0.075, -0.51), (0.22, 0.11, 0.32), lmat)
b.hit((-0.64, 0.86, -0.51), (2.10, 1.72, 0.46))

# C) Substantial Masonry Deck Oven (rear-west corner: x in [-3.14, -0.14], z in [-4.14, -2.32]):
# 3.00 m wide x 1.60 m deep stone-and-firebrick oven mass rising straight into the ceiling & chimney!
OV_X0, OV_X1 = IW, -0.14
OV_Z0, OV_Z1 = IN, -2.54
OV_W, OV_D = OV_X1 - OV_X0, OV_Z1 - OV_Z0
OV_XM, OV_ZM = (OV_X0 + OV_X1) / 2, (OV_Z0 + OV_Z1) / 2

b.box((OV_XM, 1.18, OV_ZM), (OV_W, 2.36, OV_D), m["stone_dark"])        # lower masonry mass
b.box((OV_XM, 1.18, OV_Z1 + 0.02), (OV_W - 0.16, 2.16, 0.04), m["brick"])  # firebrick oven face
# Stepped stone smoke hood gathering above the oven crown up to the ceiling & rear-west chimney.
b.slab(
    [(OV_X0, OV_Z1 + 0.22), (OV_X1, OV_Z1 + 0.22), (OV_X1, OV_Z0), (OV_X0, OV_Z0)],
    2.36, GF, m["stone"],
    bottom_y=[2.36, 2.36, 2.36, 2.36],
    top_y=[2.38, 2.38, GF, GF],
)
b.box(((OV_X0 + OV_X1 - 0.50) / 2, (2.36 + GF) / 2, OV_ZM - 0.10),
      (OV_W - 0.50, GF - 2.36, OV_D - 0.20), m["stone_dark"])
# Cast-iron twin deck oven doors, ash pit doors, damper pull-rod & stone peel lip.
b.box((-1.35, 0.96, OV_Z1 + 0.10), (1.76, 0.08, 0.18), m["sill_worn"])  # projecting stone peel shelf
for ox in (-1.82, -0.88):
    b.box((ox, 1.24, OV_Z1 + 0.05), (0.74, 0.44, 0.04), m["iron"])      # heavy cast-iron oven door
    b.box((ox, 1.24, OV_Z1 + 0.075), (0.58, 0.28, 0.02), m["dark"])     # recessed door panel
    b.box((ox + 0.26, 1.24, OV_Z1 + 0.10), (0.04, 0.14, 0.05), m["galv"])  # latch handle
    b.box((ox, 0.46, OV_Z1 + 0.045), (0.52, 0.32, 0.03), m["iron"])     # lower firebox/ash door
b.box((-0.42, 1.86, OV_Z1 + 0.06), (0.14, 0.14, 0.06), m["galv"])       # brass/steel pyrometer dial
b.box((-2.35, 1.86, OV_Z1 + 0.08), (0.04, 0.04, 0.16), m["iron"])       # flue damper pull rod
# Wooden baker's peel resting upright against the oven's east cheek pier (x = -0.32, z = -2.47).
b.box((-0.32, 1.15, OV_Z1 + 0.07), (0.035, 1.86, 0.035), m["timber"])
b.box((-0.32, 0.34, OV_Z1 + 0.07), (0.26, 0.38, 0.02), m["crumb"])
b.hit((OV_XM, GF / 2, (OV_Z0 + OV_Z1 + 0.22) / 2), (OV_W, GF, OV_D + 0.22))

# D) Direct Unobstructed Route from Covered Flour Delivery Door to Preparation Bench:
# 1) Slatted timber flour-dunnage pallet & stacked cloth flour sacks immediately east of door
#    (x in [+2.46, +3.12], z in [-4.06, -2.96] — keeps sacks dry off flagstones, clear of door!).
b.box((2.79, 0.05, -3.51), (0.64, 0.10, 1.06), m["timber"])
for sy, dz in ((0.19, -3.74), (0.19, -3.26), (0.37, -3.72), (0.37, -3.28), (0.55, -3.50)):
    b.box((2.79, sy, dz), (0.54, 0.18, 0.42), m["flour"])
b.hit((2.79, 0.34, -3.51), (0.66, 0.68, 1.08))

# 2) Long heavy timber preparation & dough-kneading bench along the east wall under window
#    (x in [+2.36, +3.12], z in [-2.76, -0.36]: 2.40 m long x 0.76 m deep, 0.90 m high):
PB_XM, PB_ZM = 2.74, -1.56
PB_W, PB_L = 0.76, 2.40
b.box((PB_XM, 0.88, PB_ZM), (PB_W, 0.06, PB_L), m["timber"])            # thick maple kneading top
b.box((PB_XM - 0.36, 0.95, PB_ZM), (0.04, 0.08, PB_L), m["timber"])     # back/side flour upstand
b.box((PB_XM + 0.35, 0.96, PB_ZM), (0.04, 0.10, PB_L), m["timber"])
for lx in (2.42, 3.06):
    for lz in (-2.66, -1.56, -0.46):
        b.box((lx, 0.43, lz), (0.08, 0.86, 0.08), m["timber"])
b.box((PB_XM, 0.22, PB_ZM), (PB_W - 0.10, 0.04, PB_L - 0.12), m["timber"])
# Rolling flour bins under bench, shaped dough rounds, flour dusting & stacked hotel crates on top.
for bz in (-2.15, -1.55):
    b.box((PB_XM - 0.02, 0.50, bz), (0.52, 0.52, 0.46), m["galv"])      # galvanized flour bin
    b.box((PB_XM - 0.02, 0.77, bz), (0.54, 0.03, 0.48), m["timber"])    # timber bin lid
b.box((2.68, 0.915, -1.45), (0.48, 0.01, 0.88), m["flour"])             # dusted flour patch
for dz in (-1.75, -1.50, -1.25):
    b.box((2.68, 0.95, dz), (0.20, 0.07, 0.18), m["flour"])             # proving dough loaves
b.box((2.76, 0.99, -0.68), (0.48, 0.16, 0.36), m["crate"])              # hotel order crate being packed
b.box((2.76, 1.15, -0.68), (0.48, 0.16, 0.36), m["crate"])
b.hit((PB_XM, 0.52, PB_ZM), (PB_W, 1.04, PB_L))

# --- 6. Enamel ceiling pendant lamps matching LIGHTS.
for lx, ly, lz in LIGHTS:
    b.box((lx, (GF + ly) / 2, lz), (0.025, GF - ly, 0.025), m["iron"])
    b.seen.lathe((lx, -lz), [(ly - 0.05, 0.19), (ly + 0.05, 0.05)], 10, m["galv"])
    b.box((lx, ly - 0.05, lz), (0.08, 0.05, 0.08), m["lamp"])

b.done(
    "Damhead Upper Street stone bakehouse: 7.0 x 9.0 m local rubble-stone and dressed gritstone "
    "building on a continuous 1.50 m foundation skirt (y = -1.50..0.00 m) with level y = 0.000 "
    "flagstone floor. Stepped slate roof rising from front shop (ridge 4.93 m) to rear bakehouse "
    "(ridge 5.36 m) and one stone oven chimney (6.65 m). Deep-set front shop window with worn "
    "stone sill, 1.42 x 2.30 m front customer door, 1.28 x 2.26 m covered rear flour delivery "
    "door under a 1.05 m slate canopy, bread racks, 1.04 m working aisle behind counter, "
    "substantial stone/firebrick deck oven and direct sack-to-prep-bench route. Zero at floor "
    "centre; front to +z. Solid shape: 'solid-colonly'.",
    shots=(("front", 25, 14), ("back", 205, 14)),
)
