"""Oxgate east side: branch bank with dentist and two lawyers upstairs (`oxgate_east_bank`).

Fits within the 30 x 32 m east-side bank plot (built footprint 25.4 x 21.8 m including the
west drive-up teller canopy and rear staff apron). Game axes (x east, y up, z south), front +Z,
zero at the ground floor middle.

Ground floor (y = 0.00 .. 4.40 m):
  * Monumental limestone-pilastered banking front on the west two-thirds (front-west) with a
    step-free 1.80 x 2.45 m double main doorway, terrazzo banking hall, check-writing island,
    four-position walnut and marble teller counter, manager's desk, open walk-in steel vault
    with safe-deposit boxes, west drive-up teller canopy and pneumatic kiosk, and rear staff
    door to the back parking apron.
  * Separate 1.35 x 2.35 m street door on the lower-parapet east bay (front-east) with three tenant
    plaques and a walkable stair (drawn as treads, solid as a 34-degree ramp) to the upper floor.
Upper floor (y = 4.40 .. 8.00 m):
  * Central corridor with open 1.20 x 2.20 m doorways into the dentist's suite (waiting room
    and exam room with dental chair) and two separate lawyers' offices (desks and bookcases).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_east_bank"
COLOURS = {
    "brick": ("#b7a089", 0.88),
    "brick_dark": ("#85705c", 0.90),
    "limestone": ("#d2cbb8", 0.82),
    "limestone_dark": ("#a69f8c", 0.86),
    "bronze": ("#4a3e31", 0.45),
    "glass": ("#7d9da8", 0.20),
    "terrazzo": ("#c8c3b6", 0.65),
    "floor_up": ("#9c8567", 0.78),
    "plaster": ("#e5dfd2", 0.90),
    "walnut": ("#5c3d28", 0.62),
    "marble": ("#dfd9cc", 0.48),
    "vault_steel": ("#6d757b", 0.36),
    "iron": ("#2b2f33", 0.55),
    "roof": ("#484c50", 0.92),
    "concrete": ("#97948c", 0.92),
    "asphalt": ("#4a4b4e", 0.92),
    "dental_teal": ("#3a827d", 0.55),
    "books_a": ("#7d362d", 0.75),
    "books_b": ("#2e4c66", 0.75),
    "hazard": ("#d4a332", 0.60),
    "lamp": ("#f5e6b4", 0.26),
    "sign_panel": ("#efe9d8", 0.50),
}

X0, X1 = -9.50, 11.50        # 21.00 m main building width (+ 4.10 m west drive-up = 25.10 m <= 30 m)
Z0, Z1 = -9.00, 9.00         # 18.00 m main building depth (+ rear apron & front canopy <= 32 m)
T = 0.32
FL1 = 4.40
ROOF_Y = 8.00
PAR_MAIN = 9.10
PAR_EAST = 8.55
SX0, SX1 = 9.45, 11.10       # 1.65 m wide walkable stair against east wall
SZ_START = 6.20
RUN = 1.48                   # 34.0 degrees walkable ramp


def window(b, along, at, out, mid, sill, head, w, m, frame="bronze", bars=1):
    h = head - sill
    y = (sill + head) / 2.0
    if along == "x":
        b.box((mid, y, at), (w, h, 0.06), m["glass"])
        b.hit((mid, y, at), (w, h, 0.12))
        b.box((mid, sill - 0.06, at + out * 0.18), (w + 0.22, 0.12, 0.20), m["limestone"])
        b.box((mid, head + 0.11, at + out * 0.15), (w + 0.26, 0.22, 0.14), m["limestone"])
        b.box((mid, y, at + out * 0.05), (w, 0.05, 0.05), m[frame])
        for i in range(bars):
            px = mid - w / 2.0 + w * (i + 1) / (bars + 1)
            b.box((px, y, at + out * 0.05), (0.05, h, 0.05), m[frame])
    else:
        b.box((at, y, mid), (0.06, h, w), m["glass"])
        b.hit((at, y, mid), (0.12, h, w))
        b.box((at + out * 0.18, sill - 0.06, mid), (0.20, 0.12, w + 0.22), m["limestone"])
        b.box((at + out * 0.15, head + 0.11, mid), (0.14, 0.22, w + 0.26), m["limestone"])
        b.box((at + out * 0.05, y, mid), (0.05, 0.05, w), m[frame])
        for i in range(bars):
            pz = mid - w / 2.0 + w * (i + 1) / (bars + 1)
            b.box((at + out * 0.05, y, pz), (0.05, h, 0.05), m[frame])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- 1. Ground Slab, Deep Footing Skirt, Front Walk Apron & West Drive-Up Lane ---
    b.box(((X0 + X1) / 2.0, -0.80, 0.0), (X1 - X0, 1.60, Z1 - Z0), m["limestone_dark"], solid=True)
    b.box(((X0 + X1) / 2.0, 0.02, 0.0), (X1 - X0 - 0.10, 0.04, Z1 - Z0 - 0.10), m["terrazzo"], solid=True)
    # Front limestone entrance pavement apron (+Z) & rear staff parking concrete apron (-Z)
    b.box((1.00, -0.35, Z1 + 1.05), (21.20, 0.72, 2.10), m["concrete"], solid=True)
    b.box((2.50, -0.35, Z0 - 1.15), (14.50, 0.72, 2.30), m["concrete"], solid=True)
    # West (-X) drive-up teller lane asphalt & raised teller island
    b.box((-11.65, -0.36, -0.40), (4.30, 0.72, 14.20), m["asphalt"], solid=True)
    b.box((-13.15, 0.08, -0.40), (0.76, 0.18, 6.40), m["concrete"], solid=True)

    # --- 2. Front Facade (+Z): Limestone Banking Pavilion (West) & Office Entry Bay (East) ---
    fz = Z1 - T / 2.0
    # West banking facade (x = -9.50 .. +5.80 m) clad in coursed Indiana limestone on ground floor,
    # with step-free 1.80 x 2.50 m main bank doorway centered at x = -2.00 m
    bank_front_gaps = [
        (-6.60, 2.30, 0.85, 3.55),
        (-2.00, 1.80, 0.00, 2.50),   # main bank double doorway (1.80 m wide x 2.50 m high!)
        (2.60, 2.30, 0.85, 3.55),
    ]
    b.wall("x", fz, X0, 5.80, FL1, m["limestone"], gaps=bank_front_gaps, thick=T)
    for wx in (-6.60, 2.60):
        window(b, "x", fz, 1, wx, 0.85, 3.55, 2.30, m, bars=2)

    # Monumental ground-floor limestone pilasters & projecting bank portal hood over x = -2.00 m
    for px in (-9.15, -4.30, 0.30, 5.45):
        b.box((px, FL1 / 2.0, Z1 + 0.10), (0.62, FL1, 0.24), m["limestone"])
    b.box((-2.00, 2.68, Z1 + 0.48), (2.90, 0.26, 1.04), m["bronze"], solid=True)
    b.box((-2.00, 3.52, Z1 + 0.16), (3.85, 0.62, 0.08), m["sign_panel"])
    # Open bronze-and-glass bank doors swung inward into lobby cheeks (clear 1.72 m walkthrough!)
    for sx in (-1.0, 1.0):
        b.box((-2.00 + sx * 0.86, 1.24, Z1 - T - 0.38), (0.06, 2.42, 0.76), m["bronze"])

    # East professional-lobby front bay (x = +5.80 .. +11.50 m) in warm Roman brick,
    # with separate 1.35 x 2.38 m upstairs-tenants doorway at x = +8.65 m
    b.wall("x", fz, 5.80, X1, FL1, m["brick"], gaps=[(8.65, 1.35, 0.00, 2.38)], thick=T)
    b.box((8.65, 2.52, Z1 + 0.28), (1.85, 0.16, 0.62), m["limestone"])
    b.box((8.02, 1.18, Z1 - T - 0.32), (0.06, 2.32, 0.64), m["walnut"])  # open office lobby door
    # Three separate cream directory plaques beside the east door (dentist and two lawyers)
    for k, py in enumerate((1.62, 1.36, 1.10)):
        b.box((9.68, py, Z1 + 0.04), (0.48, 0.18, 0.04), m["sign_panel"])

    # Upper front windows (+Z, y = 4.40 .. 9.10 and 8.55 m): uneven human rhythm across dentist and law suites
    up_front_west = [(-7.20, 1.50, 5.25, 7.15), (-4.50, 1.50, 5.25, 7.15),
                     (-1.20, 2.10, 5.25, 7.15), (2.60, 1.80, 5.25, 7.15)]
    b.wall("x", fz, X0, 5.80, PAR_MAIN, m["brick"], gaps=up_front_west, bottom=FL1, thick=T)
    for g in up_front_west:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m, bars=2 if g[1] > 1.7 else 1)

    up_front_east = [(7.40, 1.25, 5.30, 7.05), (10.10, 1.10, 5.55, 6.95)]
    b.wall("x", fz, 5.80, X1, PAR_EAST, m["brick"], gaps=up_front_east, bottom=FL1, thick=T)
    for g in up_front_east:
        window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m, bars=1)

    # Limestone belt course at FL1 & stepped upper parapet copings
    b.box((1.00, FL1 + 0.08, Z1 + 0.06), (21.12, 0.22, 0.16), m["limestone"])
    b.box((-1.85, PAR_MAIN + 0.08, Z1 - T / 2.0), (15.40, 0.16, T + 0.16), m["limestone"])
    b.box((8.65, PAR_EAST + 0.08, Z1 - T / 2.0), (5.80, 0.16, T + 0.16), m["limestone"])

    # --- 3. West Wall (-X) & Asymmetric Cantilevered Drive-Up Teller Canopy ---
    wx = X0 + T / 2.0
    west_gaps = [
        (4.20, 1.80, 1.00, 3.30),
        (-0.40, 2.10, 1.05, 2.55),   # drive-up bullet-glass teller window
        (-6.20, 1.40, 5.30, 7.05),
        (-1.40, 1.60, 5.30, 7.05),
        (4.20, 1.60, 5.30, 7.05),
    ]
    b.wall("z", wx, Z0, Z1, PAR_MAIN, m["brick"], gaps=west_gaps, thick=T)
    for g in west_gaps:
        window(b, "z", wx, -1, g[0], g[2], g[3], g[1], m, bars=1)
    b.box((X0 + T / 2.0, PAR_MAIN + 0.08, 0.0), (T + 0.14, 0.16, Z1 - Z0 + 0.12), m["limestone"])

    # Projecting bronze drive-up teller deal drawer and canopy (x = -13.65 .. -9.50 m)
    b.box((X0 - 0.18, 1.02, -0.40), (0.38, 0.28, 2.20), m["vault_steel"], solid=True)
    b.box((-11.58, 3.76, -0.40), (4.24, 0.28, 7.40), m["bronze"], solid=True)
    b.box((-11.58, 3.93, -0.40), (4.34, 0.08, 7.52), m["limestone"])
    b.box((-11.40, 3.60, -0.40), (1.10, 0.05, 2.80), m["lamp"])
    # Outer drive-up support column on island + pneumatic tube terminal & yellow bumper bollards
    b.box((-13.15, 1.90, -2.60), (0.28, 3.50, 0.28), m["bronze"], solid=True)
    b.box((-13.15, 1.90, 1.80), (0.28, 3.50, 0.28), m["bronze"], solid=True)
    b.box((-13.15, 0.72, -0.40), (0.44, 1.12, 0.56), m["vault_steel"], solid=True)
    for bz in (-3.35, 2.55):
        b.box((-13.15, 0.56, bz), (0.16, 0.96, 0.16), m["hazard"], solid=True)

    # --- 4. East Wall (+X) & Rear Staff Wall (-Z) ---
    ex = X1 - T / 2.0
    east_gaps = [
        (2.20, 1.00, 2.10, 3.60),    # stair landing window
        (-3.60, 1.40, 1.10, 2.80),
        (4.80, 1.40, 5.30, 7.05),
        (0.20, 1.40, 5.30, 7.05),
        (-4.80, 1.40, 5.30, 7.05),
    ]
    b.wall("z", ex, Z0, Z1, PAR_EAST, m["brick"], gaps=east_gaps, thick=T)
    for g in east_gaps:
        window(b, "z", ex, 1, g[0], g[2], g[3], g[1], m, bars=1)
    b.box((X1 - T / 2.0, PAR_EAST + 0.08, 0.0), (T + 0.14, 0.16, Z1 - Z0 + 0.12), m["limestone"])

    bz = Z0 + T / 2.0
    rear_gaps = [
        (3.20, 1.30, 0.00, 2.35),    # walkable rear staff door (1.30 x 2.35 m)
        (7.40, 1.30, 1.15, 2.70),
        (-1.20, 1.30, 1.35, 2.70),
        (-6.20, 1.40, 5.30, 7.00),
        (-1.60, 1.40, 5.30, 7.00),
        (3.40, 1.40, 5.30, 7.00),
        (8.00, 1.40, 5.30, 7.00),
    ]
    b.wall("x", bz, X0, X1, PAR_EAST, m["brick"], gaps=rear_gaps, thick=T)
    for g in rear_gaps:
        if g[2] > 0.1:
            window(b, "x", bz, -1, g[0], g[2], g[3], g[1], m, bars=1)
    b.box(((X0 + X1) / 2.0, PAR_EAST + 0.08, Z0 + T / 2.0), (X1 - X0 + 0.12, 0.16, T + 0.14), m["limestone"])
    # Rear staff door canopy, open steel door leaf, lamp, and waste bin
    b.box((3.20, 2.52, Z0 - 0.55), (2.10, 0.12, 1.15), m["bronze"], solid=True)
    b.box((3.20, 2.42, Z0 - 0.45), (0.42, 0.06, 0.22), m["lamp"])
    b.box((2.58, 1.15, Z0 + T + 0.32), (0.06, 2.28, 0.62), m["iron"])
    b.box((-2.20, 0.62, Z0 - 1.15), (1.15, 1.18, 0.88), m["iron"], solid=True)

    # --- 5. Upper Floor Slab (with Stairwell Hole), Roof, & Rooftop Units ---
    rise = FL1
    run_len = rise * RUN            # 6.51 m (from z = +6.20 to z = -0.31 m)
    z_top = SZ_START - run_len
    hx0, hx1, hz0, hz1 = SX0 - 0.06, X1 - T, z_top - 0.05, SZ_START + 0.05
    ix0, ix1, iz0, iz1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    for a, c, d, e in ((ix0, hx0, iz0, iz1), (hx0, hx1, iz0, hz0), (hx0, hx1, hz1, iz1)):
        if c - a > 0.02 and e - d > 0.02:
            b.box(((a + c) / 2.0, FL1 - 0.12, (d + e) / 2.0), (c - a, 0.24, e - d), m["floor_up"], solid=True)

    # Roof slab at y = 8.00 m + HVAC condensers + brick boiler flue on rear-west
    b.box(((ix0 + ix1) / 2.0, ROOF_Y - 0.15, 0.0), (ix1 - ix0, 0.30, iz1 - iz0), m["roof"], solid=True)
    b.box((-4.50, ROOF_Y + 0.48, -3.80), (2.20, 0.96, 1.60), m["vault_steel"], solid=True)
    b.box((3.20, ROOF_Y + 0.40, -4.20), (1.50, 0.80, 1.30), m["vault_steel"], solid=True)
    b.box((-8.20, PAR_MAIN + 0.65, -7.80), (0.96, 1.60, 0.96), m["brick_dark"])

    # --- 6. Ground-Floor Interior: Bank Hall, Teller Counter, Open Vault & East Stair Hall ---
    # Fire wall separating the ground-floor bank from the east upstairs-office stair hall (x = +6.10 m),
    # with an internal Connecting Fire Doorway at z = -6.20 m (1.20 x 2.25 m clear)
    b.wall("z", 6.10, iz0, iz1, FL1 - 0.24, m["plaster"], gaps=[(-6.20, 1.25, 0.0, 2.25)], thick=0.22)

    # Walkable stair flight up the east hall (x = 9.45 .. 11.10 m, z = +6.20 -> -0.31 m)
    n_steps = 24
    for i in range(n_steps):
        za = SZ_START - run_len * i / n_steps
        zb = SZ_START - run_len * (i + 1) / n_steps
        top_y = FL1 * (i + 1) / n_steps
        b.box(((SX0 + SX1) / 2.0, top_y - 0.09, (za + zb) / 2.0), (SX1 - SX0, 0.18, za - zb + 0.01), m["walnut"])
    b.slab([(SX0, SZ_START), (SX1, SZ_START), (SX1, z_top), (SX0, z_top)],
           0.0, FL1, m["walnut"], solid=True, seen=False,
           top_y=[0.0, 0.0, FL1, FL1], bottom_y=[-0.22, -0.22, FL1 - 0.22, FL1 - 0.22])
    # Upstairs stairwell safety guardrail along x = SX0 - 0.08
    b.box((SX0 - 0.08, FL1 + 0.50, (z_top + SZ_START) / 2.0), (0.10, 1.00, SZ_START - z_top), m["iron"], solid=True)

    # Four-position Walnut & Marble Teller Counter (z = -1.60 m, x = -3.40 .. +4.60 m, leaving wide aisles)
    b.box((0.60, 0.54, -1.60), (8.00, 1.08, 0.76), m["walnut"], solid=True)
    b.box((0.60, 1.11, -1.60), (8.12, 0.06, 0.88), m["marble"], solid=True)
    for tx in (-2.30, -0.40, 1.50, 3.40):
        b.box((tx, 1.48, -1.42), (1.35, 0.68, 0.04), m["glass"])
        b.box((tx, 1.15, -1.35), (0.42, 0.03, 0.28), m["bronze"])
    # Check-writing stand in banking lobby (x = +2.40 m, z = +3.60 m, plenty of clear space from door)
    b.box((2.40, 0.54, 3.60), (1.80, 1.08, 0.68), m["walnut"], solid=True)
    b.box((2.40, 1.10, 3.60), (1.88, 0.05, 0.76), m["marble"])
    # Open-plan branch manager's desk & visitor chairs on front-west corner (x = -6.60 m, z = +5.20 m)
    b.box((-6.60, 0.38, 5.20), (1.70, 0.76, 0.85), m["walnut"], solid=True)
    b.box((-6.60, 0.44, 6.45), (0.62, 0.88, 0.58), m["bronze"], solid=True)

    # Walk-in Reinforced Concrete & Steel Bank Vault (x = -9.18 .. -4.20 m, z = -8.68 .. -3.40 m)
    # Open 1.35 x 2.25 m vault doorway on its east face (x = -4.20 m, z = -5.80 m) with swung circular door!
    b.wall("z", -4.20, iz0, -3.40, 3.60, m["vault_steel"], gaps=[(-5.80, 1.35, 0.0, 2.25)], thick=0.36)
    b.wall("x", -3.40, ix0, -4.02, 3.60, m["vault_steel"], thick=0.36)
    b.box((-6.69, 3.68, -6.04), (5.34, 0.20, 5.64), m["vault_steel"], solid=True)
    # Massive round steel vault door swung open outside to the north of the doorway (x = -3.35, z = -7.25)
    b.seen.disc((-3.35, 7.25, 1.12), 0.92, 0.24, m["vault_steel"], axis="y", sides=14, cap=m["bronze"])
    b.hit((-3.35, 1.12, -7.25), (1.84, 2.20, 0.30))
    # Safe-deposit box tiers lining interior back wall of vault
    b.box((-6.80, 1.25, -8.35), (4.20, 2.40, 0.42), m["vault_steel"], solid=True)

    # Ground-floor ceiling light panels
    for lx in (-5.60, -1.20, 3.20):
        for lz in (-4.80, 1.20, 5.80):
            if not (lx < -3.8 and lz < -3.0):
                b.box((lx, FL1 - 0.28, lz), (1.40, 0.06, 0.55), m["lamp"])

    # --- 7. Second-Floor Interior: Dentist's Suite & Two Lawyers' Offices (all walkable!) ---
    # East-west central corridor wall at z = -1.60 m with three open 1.20 x 2.20 m suite doorways
    b.wall("x", -1.60, ix0, SX0 - 0.30, ROOF_Y - 0.20, m["plaster"],
           gaps=[(-6.20, 1.25, FL1, FL1 + 2.22), (0.20, 1.25, FL1, FL1 + 2.22), (5.80, 1.25, FL1, FL1 + 2.22)],
           bottom=FL1, thick=0.16)
    # Partition dividing Dentist (-9.18..-2.80) from Lawyer 1 (-2.80..+3.20) and Lawyer 2 (+3.20..+9.10)
    b.wall("z", -2.80, -1.60, iz1, ROOF_Y - 0.20, m["plaster"], bottom=FL1, thick=0.16)
    b.wall("z", 3.20, -1.60, iz1, ROOF_Y - 0.20, m["plaster"], bottom=FL1, thick=0.16)

    # Dentist's Suite (front-west): reclined teal dental chair, instrument pedestal & overhead light
    b.box((-6.40, FL1 + 0.34, 4.40), (0.68, 0.42, 1.65), m["dental_teal"], solid=True)
    b.box((-6.40, FL1 + 0.72, 5.10), (0.64, 0.52, 0.22), m["dental_teal"])
    b.box((-5.35, FL1 + 0.55, 4.40), (0.42, 1.10, 0.42), m["marble"], solid=True)
    b.beam((-5.35, FL1 + 1.10, 4.40), (-6.25, FL1 + 1.65, 4.40), 0.06, 0.06, m["vault_steel"])

    # Lawyer 1 (front-centre) & Lawyer 2 (front-east): mahogany desks & law bookcases
    for lx_off, book_role in ((0.20, "books_a"), (6.10, "books_b")):
        b.box((lx_off, FL1 + 0.38, 4.80), (1.65, 0.76, 0.82), m["walnut"], solid=True)
        b.box((lx_off - 2.15, FL1 + 1.05, 3.20), (0.38, 2.10, 3.40), m["walnut"], solid=True)
        b.box((lx_off - 1.94, FL1 + 1.15, 3.20), (0.06, 1.65, 3.10), m[book_role])
        b.box((lx_off, ROOF_Y - 0.26, 3.20), (1.20, 0.06, 0.50), m["lamp"])

    notes = (
        "East-side branch bank with dentist and two lawyers upstairs (25.4 x 21.8 m within the "
        "30 x 32 m plot; main limestone parapet 9.26 m, east office bay 8.71 m). Ground-floor bank "
        "has a step-free 1.80 x 2.50 m main doorway, terrazzo lobby, four-station teller counter, "
        "manager desk, open walk-in steel vault, west drive-up teller canopy, and 1.30 m rear "
        "staff door. Separate 1.35 m east street door leads up a walkable stair (34-degree solid "
        "ramp) to the dentist suite and two lawyers offices. Blank sign_panel plaques; solid shape: "
        "solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (30.5, 24.0, 11.5), shots=(("front", 326, 15), ("back", 146, 15)), middle=bl((-0.8, 4.3, 0.0)))


if __name__ == "__main__":
    build()
