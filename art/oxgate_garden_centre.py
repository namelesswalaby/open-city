"""Oxgate east side: farm-family garden centre and feed store (`oxgate_garden_centre`).

Fits within the 40 x 25 m plot (built footprint 36.2 x 22.8 m). Game axes (x east, y up, z south),
front +Z, rear gravel-and-pots yard on -Z, zero at ground floor middle.

Asymmetric two-part building with fenced rear gravel nursery yard:
  1. West barn-red timber feed and seed store (x = -18.0 .. +2.0 m, z = -1.2 .. +10.4 m):
     corrugated metal gable roof (ridge 6.55 m) with ridge ventilator, covered cedar front porch
     (z = +10.4 .. +12.5 m) with bagged soil stacks and half-barrel planters, 1.60 x 2.38 m open
     front doorway, 2.40 x 2.60 m open west side pickup-loading bay, 1.60 m rear yard doorway,
     and 1.50 m interior doorway into the greenhouse. Inside: timber counter, feed-sack pallets,
     and seed racks.
  2. East attached glass and aluminum walk-in greenhouse (x = +2.0 .. +17.5 m, z = -0.6 .. +9.8 m):
     concrete knee wall, pitched glass roof (ridge 4.65 m), 1.45 x 2.28 m open front and rear
     doorways, and three cedar propagation benches stocked with terracotta pots and seedlings.
  3. Rear fenced gravel and pots yard (x = -18.0 .. +17.5 m, z = -10.2 .. -0.6 m):
     crushed stone pad, cedar post-and-rail nursery fence with wide 3.20 m open rear gate, nested
     terracotta and glazed pots, nursery sapling tables, three bulk mulch and gravel bunkers, and
     a galvanized rainwater tank. Solid collider: solid-colonly.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_garden_centre"
COLOURS = {
    "siding_red": ("#8f342a", 0.86),
    "trim_cream": ("#e5dfd0", 0.78),
    "tin_roof": ("#7d858b", 0.48),
    "tin_dark": ("#4c5358", 0.55),
    "block_base": ("#9c978d", 0.90),
    "concrete": ("#918e86", 0.92),
    "gravel": ("#aba596", 0.95),
    "cedar": ("#87603c", 0.76),
    "cedar_dark": ("#5c4128", 0.82),
    "alu_frame": ("#b4bec5", 0.38),
    "glass_house": ("#8cb4bc", 0.22),
    "terracotta": ("#b85d38", 0.74),
    "pot_blue": ("#35627d", 0.50),
    "foliage": ("#4d8237", 0.82),
    "bloom_gold": ("#d4a22f", 0.72),
    "bloom_red": ("#b83a34", 0.72),
    "sack_burlap": ("#bfa67a", 0.85),
    "sack_green": ("#3d6b47", 0.75),
    "mulch_dark": ("#4a3525", 0.92),
    "lamp": ("#f5e6b4", 0.26),
    "sign_panel": ("#f1ead9", 0.50),
}

SX0, SX1 = -18.00, 2.00      # 20.00 m feed store width
SZ0, SZ1 = -1.20, 10.40      # 11.60 m feed store depth (+ 2.10 m front porch to +12.50 m)
GX0, GX1 = 2.00, 17.50       # 15.50 m attached greenhouse width (total width 35.50 m <= 40 m)
GZ0, GZ1 = -0.60, 9.80       # 10.40 m greenhouse depth
YZ0 = -10.20                 # rear gravel yard back fence (-10.20 .. +12.50 = 22.70 m <= 25 m)
T = 0.26
STORE_EAVE = 4.25
STORE_RIDGE = 6.55
GH_EAVE = 2.80
GH_RIDGE = 4.65


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["siding_red"]

    # --- 1. Ground Floors, Deep Footings, Front Porch & Rear Gravel Nursery Yard ---
    b.box(((SX0 + SX1) / 2.0, -0.75, (SZ0 + SZ1) / 2.0), (SX1 - SX0, 1.50, SZ1 - SZ0), m["block_base"], solid=True)
    b.box(((GX0 + GX1) / 2.0, -0.75, (GZ0 + GZ1) / 2.0), (GX1 - GX0, 1.50, GZ1 - GZ0), m["block_base"], solid=True)
    b.box(((SX0 + SX1) / 2.0, 0.02, (SZ0 + SZ1) / 2.0), (SX1 - SX0 - 0.10, 0.04, SZ1 - SZ0 - 0.10), m["concrete"], solid=True)
    b.box(((GX0 + GX1) / 2.0, 0.02, (GZ0 + GZ1) / 2.0), (GX1 - GX0 - 0.10, 0.04, GZ1 - GZ0 - 0.10), m["concrete"], solid=True)

    # Front porch slab (+Z: z = +10.40 .. +12.50 m) & greenhouse entry walk
    b.box(((SX0 + SX1) / 2.0, -0.35, SZ1 + 1.05), (SX1 - SX0 + 0.20, 0.74, 2.10), m["concrete"], solid=True)
    b.box((9.75, -0.35, GZ1 + 0.90), (4.20, 0.72, 1.80), m["concrete"], solid=True)

    # Rear Yard of Gravel and Pots (x = -18.00 .. +17.50 m, z = -10.20 .. -0.60 m)
    b.box(((-18.00 + 17.50) / 2.0, -0.36, (YZ0 - 0.60) / 2.0), (35.50, 0.76, 9.60), m["gravel"], solid=True)

    # --- 2. West Barn-Red Feed & Seed Store (x = -18.00 .. +2.00 m) ---
    sfz = SZ1 - T / 2.0
    sbz = SZ0 + T / 2.0
    # Front wall (+Z): 1.60 x 2.38 m open front customer door at x = -8.00 m, flanked by two multi-pane windows
    b.wall("x", sfz, SX0, SX1, STORE_EAVE, m["siding_red"],
           gaps=[(-13.60, 3.60, 0.88, 2.85), (-8.00, 1.60, 0.00, 2.38), (-2.40, 3.80, 0.88, 2.85)], thick=T)
    for wx, ww in ((-13.60, 3.60), (-2.40, 3.80)):
        b.box((wx, 1.865, sfz), (ww - 0.04, 1.96, 0.06), m["glass_house"])
        b.hit((wx, 1.865, sfz), (ww, 1.98, 0.12))
        b.box((wx, 0.82, SZ1 + 0.06), (ww + 0.20, 0.10, 0.14), m["trim_cream"])
        b.box((wx, 2.90, SZ1 + 0.05), (ww + 0.24, 0.12, 0.12), m["trim_cream"])
        for mx in (wx - ww / 4.0, wx + ww / 4.0):
            b.box((mx, 1.865, SZ1 + 0.03), (0.06, 1.96, 0.06), m["trim_cream"])
    # Open double barn-style shop doors swung inside + overhead rustic sign board
    for dx in (-0.76, 0.76):
        b.box((-8.00 + dx, 1.18, SZ1 - T - 0.36), (0.06, 2.32, 0.72), m["cedar_dark"])
    b.box((-8.00, 3.70, SZ1 + 0.10), (9.40, 0.68, 0.08), m["sign_panel"])

    # Covered Front Timber Porch Roof (z = +10.40 .. +12.50 m, sloping from y = 3.32 down to 2.75 m)
    porch_out = [(SX0 - 0.10, SZ1 + 2.15), (SX1 + 0.10, SZ1 + 2.15), (SX1 + 0.10, SZ1), (SX0 - 0.10, SZ1)]
    b.slab(porch_out, 0.0, 0.0, m["tin_roof"], solid=True,
           top_y=[2.82, 2.82, 3.38, 3.38], bottom_y=[2.68, 2.68, 3.24, 3.24])
    for px in (-17.50, -12.60, -9.40, -6.60, -1.80, 1.60):
        b.box((px, 1.36, SZ1 + 1.95), (0.18, 2.72, 0.18), m["cedar"], solid=True)
    # Porch displays: bagged soil pallet on west porch & two flowering cedar barrel planters
    b.box((-15.20, 0.36, SZ1 + 1.05), (2.20, 0.72, 1.10), m["sack_green"], solid=True)
    for bx_p in (-10.10, -5.90):
        b.seen.lathe((bx_p, -(SZ1 + 1.65)), [(0.02, 0.34), (0.56, 0.40)], 10, m["cedar_dark"])
        b.seen.lathe((bx_p, -(SZ1 + 1.65)), [(0.56, 0.36), (0.88, 0.22), (0.96, 0.0)], 8, m["foliage"])
        b.hit((bx_p, 0.45, SZ1 + 1.65), (0.80, 0.90, 0.80))

    # West Gable Wall (-X): open 2.40 x 2.65 m feed pickup-loading bay at z = +4.60 m!
    swx = SX0 + T / 2.0
    b.wall("z", swx, SZ0, SZ1, STORE_EAVE, m["siding_red"],
           gaps=[(4.60, 2.40, 0.00, 2.65), (-0.10, 1.30, 1.15, 2.60)], thick=T)
    b.box((swx, 1.88, -0.10), (0.06, 1.44, 1.26), m["glass_house"])
    b.hit((swx, 1.88, -0.10), (0.12, 1.45, 1.30))
    b.box((SX0 - 0.18, 2.82, 4.60), (0.36, 0.34, 2.68), m["tin_dark"])  # rolled shutter hood

    # Rear Feed-Store Wall (-Z): wide 1.60 x 2.35 m open doorway out to the gravel yard at x = -6.50 m
    b.wall("x", sbz, SX0, SX1, STORE_EAVE, m["siding_red"],
           gaps=[(-6.50, 1.60, 0.00, 2.35), (-13.20, 2.20, 1.10, 2.65), (-1.40, 1.60, 1.10, 2.65)], thick=T)
    for wx, ww in ((-13.20, 2.20), (-1.40, 1.60)):
        b.box((wx, 1.88, sbz), (ww - 0.04, 1.54, 0.06), m["glass_house"])
        b.hit((wx, 1.88, sbz), (ww, 1.55, 0.12))

    # Party Wall between Feed Store and Attached Greenhouse (x = +2.00 m):
    # Open 1.55 x 2.32 m walkthrough portal at z = +4.60 m!
    b.wall("z", SX1 - T / 2.0, SZ0, SZ1, STORE_EAVE, m["siding_red"],
           gaps=[(4.60, 1.55, 0.00, 2.32)], thick=T)

    # Corrugated Metal Pitched Gable Roof over Feed Store + Louvered Ridge Cupola
    b.gable(((SX0 + SX1) / 2.0, STORE_EAVE, (SZ0 + SZ1) / 2.0),
            (SX1 - SX0 + 0.50, SZ1 - SZ0 + 0.60), STORE_RIDGE - STORE_EAVE,
            m["tin_roof"], ridge="x", ends=m["siding_red"])
    b.box((-8.00, STORE_RIDGE + 0.30, (SZ0 + SZ1) / 2.0), (3.20, 0.62, 1.15), m["siding_red"])
    b.gable((-8.00, STORE_RIDGE + 0.60, (SZ0 + SZ1) / 2.0), (3.44, 1.32), 0.42,
            m["tin_dark"], ridge="x", ends=m["trim_cream"], solid=False)

    # Feed Store Interior: sales counter, three feed-sack pallet stacks, and tall seed-packet racks
    b.box((-11.80, 0.52, 7.20), (3.60, 1.04, 0.78), m["cedar"], solid=True)
    for px, pz, role in ((-14.80, 1.60, "sack_burlap"), (-11.40, 1.60, "sack_green"), (-14.80, -0.10, "sack_burlap")):
        b.box((px, 0.48, pz), (2.10, 0.96, 1.40), m[role], solid=True)
    for rx in (-3.80, -0.80):
        b.box((rx, 0.95, 2.20), (0.76, 1.90, 4.40), m["cedar_dark"], solid=True)
        b.box((rx, 1.25, 2.20), (0.84, 0.42, 4.10), m["bloom_gold"])

    # --- 3. East Attached Glass & Aluminum Walk-In Greenhouse (x = +2.00 .. +17.50 m) ---
    g_cx, g_cz = (GX0 + GX1) / 2.0, (GZ0 + GZ1) / 2.0
    gw_x, gw_z = GX1 - GX0, GZ1 - GZ0

    # Front (+Z at GZ1) & Rear (-Z at GZ0) greenhouse walls: concrete knee wall (0.82 m) + glass above,
    # each with an open 1.50 x 2.30 m walkthrough doorway at x = +9.75 m!
    for gz_face in (GZ1 - 0.10, GZ0 + 0.10):
        b.wall("x", gz_face, GX0, GX1, 0.82, m["block_base"],
               gaps=[(9.75, 1.50, 0.00, 0.82)], thick=0.20)
        b.wall("x", gz_face, GX0, GX1, GH_EAVE, m["glass_house"],
               gaps=[(9.75, 1.50, 0.82, 2.30)], bottom=0.82, thick=0.08)
        # Aluminum door frame portal around x = +9.75 m
        for sx in (-0.79, 0.79):
            b.box((9.75 + sx, 1.15, gz_face), (0.08, 2.30, 0.14), m["alu_frame"])
        b.box((9.75, 2.34, gz_face), (1.66, 0.08, 0.14), m["alu_frame"])

    # East outer greenhouse side wall (+X at GX1): concrete knee wall + glass pane wall
    b.wall("z", GX1 - 0.10, GZ0, GZ1, 0.82, m["block_base"], thick=0.20)
    b.wall("z", GX1 - 0.06, GZ0, GZ1, GH_EAVE, m["glass_house"], bottom=0.82, thick=0.08)

    # Pitched Translucent Glass Greenhouse Gable Roof + Aluminum Framing Ribs every ~2.58 m
    b.gable((g_cx, GH_EAVE, g_cz), (gw_x + 0.16, gw_z + 0.16), GH_RIDGE - GH_EAVE,
            m["glass_house"], ridge="x", ends=m["glass_house"])
    for i in range(7):
        rx = GX0 + 0.08 + i * ((gw_x - 0.16) / 6.0)
        for sz in (GZ0 + 0.06, GZ1 - 0.06):
            b.box((rx, (0.82 + GH_EAVE) / 2.0, sz), (0.08, GH_EAVE - 0.82, 0.12), m["alu_frame"])
        b.beam((rx, GH_EAVE, GZ0), (rx, GH_RIDGE + 0.04, g_cz), 0.09, 0.10, m["alu_frame"])
        b.beam((rx, GH_RIDGE + 0.04, g_cz), (rx, GH_EAVE, GZ1), 0.09, 0.10, m["alu_frame"])
    b.box((g_cx, GH_RIDGE + 0.05, g_cz), (gw_x + 0.24, 0.10, 0.14), m["alu_frame"])

    # Greenhouse Interior: three cedar plant benches (leaving wide clear aisles from all 3 doors!)
    for bx_b, bz_b, blen in ((5.60, 7.20, 4.40), (13.80, 4.60, 6.60), (5.60, 1.80, 4.40)):
        b.box((bx_b, 0.44, bz_b), (blen, 0.88, 1.35), m["cedar"], solid=True)
        b.box((bx_b, 0.98, bz_b - 0.25), (blen - 0.30, 0.22, 0.50), m["foliage"])
        b.box((bx_b, 1.00, bz_b + 0.30), (blen - 0.40, 0.24, 0.44),
              m["bloom_red"] if bx_b > 10.0 else m["terracotta"])

    # --- 4. Rear Fenced Yard of Gravel and Pots (z = -10.20 .. -0.60 m) ---
    # Cedar post-and-rail perimeter nursery fence with a wide 3.40 m open rear gate (x = +0.50 .. +3.90 m)!
    def _fence_run(x0, y_h, z0, x1, z1):
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        lx, lz = abs(x1 - x0), abs(z1 - z0)
        along_x = lx >= lz
        span = lx if along_x else lz
        n_p = max(2, int(span / 2.4) + 1)
        for k in range(n_p):
            t = k / max(1, n_p - 1)
            px = x0 + (x1 - x0) * t
            pz = z0 + (z1 - z0) * t
            b.box((px, y_h / 2.0, pz), (0.12, y_h, 0.12), m["cedar_dark"], solid=True)
        for ry in (0.45, 0.95, 1.38):
            b.box((cx, ry, cz), (lx + 0.10 if along_x else 0.07, 0.08, 0.07 if along_x else lz + 0.10), m["cedar"])
        b.hit((cx, y_h / 2.0, cz), (lx + 0.12 if along_x else 0.14, y_h, 0.14 if along_x else lz + 0.12))

    _fence_run(SX0, 1.48, SZ0, SX0, YZ0)            # west yard fence
    _fence_run(GX1, 1.48, GZ0, GX1, YZ0)            # east yard fence
    _fence_run(SX0, 1.48, YZ0, 0.50, YZ0)           # rear-west fence up to open 3.40 m gate
    _fence_run(3.90, 1.48, YZ0, GX1, YZ0)           # rear-east fence past open gate
    # Open cedar yard gate leaf swung inward at x = +0.55 m (keeping full 3.30 m walkthrough opening!)
    b.box((0.58, 0.72, YZ0 + 0.85), (0.08, 1.32, 1.65), m["cedar"])

    # Three timber bulk-material storage bunkers along rear-west fence (gravel, dark bark mulch, compost)
    bunkers = [(-15.20, "gravel"), (-11.60, "mulch_dark"), (-8.00, "sack_burlap")]
    for bx_k, mat_k in bunkers:
        b.box((bx_k, 0.55, YZ0 + 1.35), (3.10, 1.10, 2.20), m["cedar_dark"], solid=True)
        b.box((bx_k, 0.68, YZ0 + 1.45), (2.75, 0.90, 1.90), m[mat_k], solid=True)

    # Clusters of terracotta and blue-glazed ceramic pots & outdoor nursery sapling benches in east gravel yard
    pot_spots = [
        (6.20, -4.40, 0.36, 0.62, "terracotta"),
        (7.10, -4.60, 0.28, 0.48, "terracotta"),
        (6.65, -3.70, 0.32, 0.54, "pot_blue"),
        (13.80, -3.80, 0.40, 0.70, "terracotta"),
        (14.75, -4.10, 0.30, 0.52, "pot_blue"),
        (14.20, -3.05, 0.26, 0.44, "terracotta"),
    ]
    for px, pz, pr, ph, prole in pot_spots:
        b.seen.lathe((px, -pz), [(0.02, pr * 0.72), (ph, pr)], 10, m[prole])
        b.hit((px, ph / 2.0, pz), (pr * 2.0, ph, pr * 2.0))

    # Two outdoor nursery sapling tables on east gravel yard (leaving wide path from greenhouse to rear gate!)
    for ty_z in (-6.80, -8.60):
        b.box((11.20, 0.42, ty_z), (4.60, 0.84, 1.15), m["cedar"], solid=True)
        for sx_t in (-1.50, 0.0, 1.50):
            b.seen.lathe((11.20 + sx_t, -ty_z), [(0.84, 0.20), (1.12, 0.26)], 8, m["terracotta"])
            b.seen.lathe((11.20 + sx_t, -ty_z), [(1.12, 0.38), (1.75, 0.20), (1.92, 0.0)], 7, m["foliage"])

    # Galvanized corrugated rainwater harvesting tank at rear-east corner of greenhouse (+16.1, -1.65)
    b.seen.lathe((16.10, 1.65), [(0.02, 0.72), (2.15, 0.72), (2.30, 0.0)], 12, m["tin_roof"])
    b.hit((16.10, 1.15, -1.65), (1.45, 2.30, 1.45))

    notes = (
        "East-side garden centre and feed store (35.8 x 22.8 m within the 40 x 25 m plot; feed "
        "barn ridge 7.57 m, attached glass greenhouse ridge 4.70 m). Barn-red vertical-board feed "
        "store on the west with tin gable roof, cupola, covered front porch, 1.60 m front and rear "
        "doors, 2.40 m west pickup loading bay, counter, feed-sack pallets, and seed racks; "
        "connected internally to an east aluminum-and-glass greenhouse with 1.50 m front and rear "
        "doors and three plant benches. Behind (-Z) lies a fenced crushed-stone yard with a 3.40 m "
        "open gate, terracotta and glazed pots, sapling tables, bulk mulch bunkers, and rainwater "
        "cistern. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (46.0, 27.0, 9.5), shots=(("front", 328, 17), ("back", 148, 17)), middle=bl((-0.2, 2.8, 0.8)))


if __name__ == "__main__":
    build()
