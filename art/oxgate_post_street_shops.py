"""Oxgate east side: Post Street shops with four shops and six flats over (`oxgate_post_street_shops`).

Fits within the 55 x 24 m Post Street plot (built footprint 47.4 x 20.4 m including front pavement
apron, rear back-lane loading apron, bins, and rear fire escape). Game axes (x east, y up, z south),
front +Z on Post Street, rear -Z on the back lane, zero at ground floor middle.

Ground floor (y = 0.00 .. 4.20 m) — four unequal walkable shops plus residential stair hall:
  1. Laundry (x = -23.0 .. -11.4 m): sky-blue fascia, 1.35 x 2.35 m open door, rows of washers,
     dryer bank, and folding table.
  2. Takeaway (x = -11.4 .. -1.6 m): red pitched awning, 1.25 x 2.35 m open door, stainless order
     counter, blank menu boards, waiting bench, and rear galvanized kitchen exhaust flue.
  *  Flats stair hall (x = -1.6 .. +1.6 m): limestone lintel portal, 1.30 x 2.38 m open street
     door, six-mailbox cluster, and walkable stair (backed by a 34-degree solid ramp) to the
     upper corridor.
  3. Shoe repair (x = +1.6 .. +9.8 m): narrow dark-timber front, 1.20 x 2.30 m open door, cobbler
     counter, finishing machine, and boot shelves.
  4. Video shop hanging on (x = +9.8 .. +23.0 m): cobalt-blue and yellow corner storefront,
     night-drop box, 1.40 x 2.35 m open door, tape racks, and counter.
Upper floor (y = 4.20 .. 7.60 m):
  * Central corridor serving six flats (two open into walkable living rooms, four closed flat
    doors), two projecting front bay windows, uneven sash rhythm, and rear steel fire gallery.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_post_street_shops"
COLOURS = {
    "brick": ("#a96649", 0.88),
    "brick_dark": ("#784631", 0.90),
    "limestone": ("#cfc7b4", 0.84),
    "laundry_blue": ("#36769c", 0.50),
    "takeaway_red": ("#a6382b", 0.65),
    "cobbler_brown": ("#4a3222", 0.58),
    "video_cobalt": ("#24468e", 0.48),
    "video_yellow": ("#d9ad30", 0.52),
    "glass": ("#7d9ea9", 0.20),
    "floor_shop": ("#c5bfb0", 0.70),
    "floor_video": ("#3b4b63", 0.82),
    "floor_up": ("#927758", 0.78),
    "plaster": ("#e5dfd2", 0.90),
    "wood": ("#785334", 0.70),
    "door": ("#593a24", 0.60),
    "stainless": ("#b8c0c7", 0.38),
    "washer_white": ("#e6e8ea", 0.45),
    "iron": ("#292d30", 0.56),
    "roof": ("#494d52", 0.92),
    "concrete": ("#96938b", 0.92),
    "bin_green": ("#2e523f", 0.72),
    "lamp": ("#f5e6b4", 0.26),
    "sign_panel": ("#f1eadb", 0.50),
}

X0, X1 = -23.00, 23.00       # 46.00 m building width (<= 55 m)
Z0, Z1 = -7.70, 7.70         # 15.40 m building depth (+ front walk & rear lane apron = 20.3 m <= 24 m)
T = 0.30
FL1 = 4.20
ROOF_Y = 7.60
PAR_Y = 8.25
RUN = 1.48                   # 34.0-degree walkable stair ramp


def window(b, along, at, out, mid, sill, head, w, m, frame="wood", bars=1):
    h = head - sill
    y = (sill + head) / 2.0
    if along == "x":
        b.box((mid, y, at), (w, h, 0.06), m["glass"])
        b.hit((mid, y, at), (w, h, 0.12))
        b.box((mid, sill - 0.06, at + out * 0.17), (w + 0.18, 0.12, 0.18), m["limestone"])
        b.box((mid, head + 0.10, at + out * 0.14), (w + 0.24, 0.20, 0.12), m["limestone"])
        b.box((mid, y, at + out * 0.05), (w, 0.05, 0.05), m[frame])
        for i in range(bars):
            px = mid - w / 2.0 + w * (i + 1) / (bars + 1)
            b.box((px, y, at + out * 0.05), (0.045, h, 0.05), m[frame])
    else:
        b.box((at, y, mid), (0.06, h, w), m["glass"])
        b.hit((at, y, mid), (0.12, h, w))
        b.box((at + out * 0.17, sill - 0.06, mid), (0.18, 0.12, w + 0.18), m["limestone"])
        b.box((at + out * 0.14, head + 0.10, mid), (0.12, 0.20, w + 0.24), m["limestone"])
        b.box((at + out * 0.05, y, mid), (0.05, 0.05, w), m[frame])
        for i in range(bars):
            pz = mid - w / 2.0 + w * (i + 1) / (bars + 1)
            b.box((at + out * 0.05, y, pz), (0.05, h, 0.045), m[frame])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick"]

    # --- 1. Ground Floor Slabs, Perimeter Footing, Front Sidewalk & Rear Back-Lane Apron ---
    b.box((0.0, -0.80, 0.0), (X1 - X0, 1.60, Z1 - Z0), m["brick_dark"], solid=True)
    b.box((-6.60, 0.02, 0.0), (32.80, 0.04, Z1 - Z0 - 0.10), m["floor_shop"], solid=True)
    b.box((16.40, 0.022, 0.0), (13.10, 0.04, Z1 - Z0 - 0.10), m["floor_video"], solid=True)
    # Post Street front walk (+Z) & back-lane van and bin pad (-Z)
    b.box((0.0, -0.36, Z1 + 0.95), (X1 - X0 + 1.20, 0.72, 1.90), m["concrete"], solid=True)
    b.box((0.0, -0.36, Z0 - 1.45), (X1 - X0 + 0.60, 0.72, 2.90), m["concrete"], solid=True)

    # --- 2. Ground-Floor Front (+Z): Four Unequal Shopfronts & Residential Stair Portal ---
    fz = Z1 - T / 2.0
    # Masonry dividing piers between the four shops and central flats doorway
    front_ground_gaps = [
        # Shop 1 Laundry (-23.0 .. -11.4): wide window (-18.6, w=6.8) + open door (-13.2, w=1.35)
        (-18.60, 6.80, 0.80, 3.15),
        (-13.20, 1.35, 0.00, 2.38),
        # Shop 2 Takeaway (-11.4 .. -1.6): window (-8.6, w=4.2) + open door (-4.4, w=1.28)
        (-8.60, 4.20, 0.88, 3.10),
        (-4.40, 1.28, 0.00, 2.38),
        # Flats stair hall (-1.6 .. +1.6): recessed 1.30 x 2.42 m apartment street door at x = 0.0
        (0.00, 1.30, 0.00, 2.42),
        # Shop 3 Shoe repair (+1.6 .. +9.8): open door (+3.3, w=1.22) + display window (+6.7, w=4.1)
        (3.30, 1.22, 0.00, 2.35),
        (6.70, 4.10, 0.85, 3.05),
        # Shop 4 Video shop (+9.8 .. +23.0): open door (+12.0, w=1.40) + wide window (+17.8, w=7.6)
        (12.00, 1.40, 0.00, 2.38),
        (17.80, 7.60, 0.78, 3.15),
    ]
    b.wall("x", fz, X0, X1, FL1, m["brick"], gaps=front_ground_gaps, thick=T)

    # Shopfront windows (with solid hit-boxes), distinct fascia bands, sign panels, and awnings:
    # 1) Laundry (-22.6 .. -11.6)
    b.box((-18.60, 1.975, fz), (6.76, 2.34, 0.06), m["glass"])
    b.hit((-18.60, 1.975, fz), (6.80, 2.35, 0.12))
    b.box((-17.20, 3.55, Z1 + 0.06), (10.80, 0.78, 0.12), m["laundry_blue"])
    b.box((-17.20, 3.55, Z1 + 0.14), (6.40, 0.48, 0.05), m["sign_panel"])

    # 2) Takeaway (-11.2 .. -1.8) with sloped red awning
    b.box((-8.60, 1.99, fz), (4.16, 2.20, 0.06), m["glass"])
    b.hit((-8.60, 1.99, fz), (4.20, 2.22, 0.12))
    b.box((-6.50, 3.55, Z1 + 0.06), (9.10, 0.74, 0.12), m["takeaway_red"])
    b.box((-6.50, 3.58, Z1 + 0.14), (5.50, 0.46, 0.05), m["sign_panel"])
    b.slab([(-11.00, Z1 + 0.04), (-2.10, Z1 + 0.04), (-2.10, Z1 + 1.25), (-11.00, Z1 + 1.25)],
           2.52, 2.58, m["takeaway_red"],
           top_y=[3.12, 3.12, 2.58, 2.58], bottom_y=[3.06, 3.06, 2.52, 2.52])

    # *) Flats entry surround (x = 0.0)
    b.box((0.00, 2.60, Z1 + 0.10), (1.80, 0.24, 0.20), m["limestone"])
    b.box((-0.58, 1.20, Z1 - T - 0.32), (0.06, 2.34, 0.62), m["door"])
    b.box((0.92, 1.38, Z1 + 0.04), (0.36, 0.42, 0.06), m["stainless"])   # apartment intercom and mail plaque

    # 3) Shoe repair (+1.8 .. +9.6)
    b.box((6.70, 1.95, fz), (4.06, 2.18, 0.06), m["glass"])
    b.hit((6.70, 1.95, fz), (4.10, 2.20, 0.12))
    b.box((5.70, 3.52, Z1 + 0.06), (7.50, 0.72, 0.12), m["cobbler_brown"])
    b.box((5.70, 3.52, Z1 + 0.14), (4.80, 0.44, 0.05), m["sign_panel"])
    # Projecting hanging boot bracket sign over cobbler door
    b.box((2.35, 3.05, Z1 + 0.42), (0.08, 0.08, 0.84), m["iron"])
    b.box((2.35, 2.74, Z1 + 0.56), (0.06, 0.46, 0.36), m["cobbler_brown"])

    # 4) Video shop hanging on (+10.0 .. +22.8) — cobalt & yellow fascia + faded posters + return drop box
    b.box((17.80, 1.965, fz), (7.56, 2.35, 0.06), m["glass"])
    b.hit((17.80, 1.965, fz), (7.60, 2.36, 0.12))
    b.box((16.40, 3.58, Z1 + 0.08), (12.60, 0.84, 0.14), m["video_cobalt"])
    b.box((16.40, 3.18, Z1 + 0.16), (12.64, 0.12, 0.06), m["video_yellow"])
    b.box((16.40, 3.62, Z1 + 0.17), (7.40, 0.50, 0.05), m["sign_panel"])
    # Faded movie poster cards inside window & blue night-return tape drop box beside door
    for px in (15.10, 17.80, 20.50):
        b.box((px, 2.10, Z1 - 0.06), (0.86, 1.18, 0.03), m["sign_panel"])
    b.box((13.35, 0.62, Z1 + 0.28), (0.58, 1.18, 0.46), m["video_cobalt"], solid=True)

    # Continuous limestone belt course above ground-floor shops (y = 4.20 m)
    b.box((0.0, FL1 + 0.06, Z1 + 0.05), (X1 - X0 + 0.16, 0.18, 0.14), m["limestone"])

    # --- 3. Upper Front (+Z, Six Flats Over): Uneven Windows, Two Projecting Bays & Stepped Centre Gable ---
    # Two projecting wood-trimmed residential bay windows at x = -16.80 m and x = +15.40 m (unequal positions!)
    up_front_gaps = [
        (-20.60, 1.15, 5.05, 6.70),
        (-16.80, 2.40, 4.85, 6.95),   # west bay opening
        (-12.60, 1.15, 5.05, 6.70),
        (-8.40, 1.50, 5.05, 6.70),
        (-4.20, 1.15, 5.05, 6.70),
        (0.00, 1.10, 5.20, 6.65),     # stair landing window
        (4.10, 1.15, 5.05, 6.70),
        (7.80, 1.50, 5.05, 6.70),
        (11.40, 1.15, 5.05, 6.70),
        (15.40, 2.40, 4.85, 6.95),    # east bay opening
        (20.10, 1.25, 5.05, 6.70),
    ]
    b.wall("x", fz, X0, X1, PAR_Y, m["brick"], gaps=up_front_gaps, bottom=FL1, thick=T)
    for g in up_front_gaps:
        if g[1] < 2.0:
            window(b, "x", fz, 1, g[0], g[2], g[3], g[1], m, bars=1)
    # Build the two projecting oriel bay windows (-16.80 and +15.40 m)
    for bx_bay, trim_role in ((-16.80, "wood"), (15.40, "cobbler_brown")):
        b.box((bx_bay, 4.72, Z1 + 0.34), (2.68, 0.24, 0.72), m["limestone"])
        b.box((bx_bay, 5.90, Z1 + 0.66), (2.46, 2.12, 0.08), m["glass"])
        for sx in (-1.22, 1.22):
            b.box((bx_bay + sx, 5.90, Z1 + 0.34), (0.08, 2.12, 0.68), m[trim_role])
        b.box((bx_bay, 7.06, Z1 + 0.36), (2.78, 0.18, 0.78), m["roof"])
        b.hit((bx_bay, 5.90, Z1 + 0.34), (2.68, 2.36, 0.72))

    # Stepped landlord parapet pediment crowning the stair hall (-2.40 .. +2.40 m, up to 9.05 m)
    b.box((0.0, PAR_Y + 0.40, fz), (4.80, 0.80, T + 0.04), m["brick"])
    b.box((0.0, PAR_Y + 0.84, fz), (5.05, 0.12, T + 0.18), m["limestone"])
    b.box((0.0, PAR_Y + 0.34, Z1 + 0.06), (1.30, 0.42, 0.06), m["limestone"])
    b.box((-12.70, PAR_Y + 0.06, fz), (20.65, 0.12, T + 0.14), m["limestone"])
    b.box((12.70, PAR_Y + 0.06, fz), (20.65, 0.12, T + 0.14), m["limestone"])

    # --- 4. West End (-X), East Corner End (+X) & Rear Back-Lane Wall (-Z) ---
    b.wall("z", X0 + T / 2.0, Z0, Z1, PAR_Y, m["brick"],
           gaps=[(-3.20, 1.30, 1.15, 2.75), (3.40, 1.25, 5.05, 6.70), (-3.20, 1.25, 5.05, 6.70)], thick=T)
    window(b, "z", X0 + T / 2.0, -1, -3.20, 1.15, 2.75, 1.30, m)
    window(b, "z", X0 + T / 2.0, -1, 3.40, 5.05, 6.70, 1.25, m)
    window(b, "z", X0 + T / 2.0, -1, -3.20, 5.05, 6.70, 1.25, m)

    # East corner wall (+X): extra video-shop side window + upper apartment windows
    b.wall("z", X1 - T / 2.0, Z0, Z1, PAR_Y, m["brick"],
           gaps=[(2.80, 3.40, 0.85, 3.05), (3.40, 1.25, 5.05, 6.70), (-3.00, 1.25, 5.05, 6.70)], thick=T)
    b.box((X1 - T / 2.0, 1.95, 2.80), (0.06, 2.18, 3.36), m["glass"])
    b.hit((X1 - T / 2.0, 1.95, 2.80), (0.12, 2.20, 3.40))
    window(b, "z", X1 - T / 2.0, 1, 3.40, 5.05, 6.70, 1.25, m)
    window(b, "z", X1 - T / 2.0, 1, -3.00, 5.05, 6.70, 1.25, m)

    # Rear back-lane wall (-Z): two open shop delivery doorways (-16.5 m into laundry, -6.5 m into takeaway),
    # rear stair-hall exit door (x = 0.0, 1.20 x 2.30 m), two closed rear shop doors, upper windows & fire gallery!
    bz = Z0 + T / 2.0
    rear_gaps = [
        (-16.50, 1.25, 0.00, 2.30),   # open laundry delivery door
        (-6.50, 1.25, 0.00, 2.30),    # open takeaway kitchen door
        (0.00, 1.22, 0.00, 2.30),     # open flats back-lane door
        (-19.80, 1.20, 5.05, 6.65),
        (-13.20, 1.20, 5.05, 6.65),
        (-6.50, 1.20, 5.05, 6.65),
        (0.00, 1.20, 4.20, 6.50),     # upper fire-gallery exit doorway
        (6.20, 1.20, 5.05, 6.65),
        (13.20, 1.20, 5.05, 6.65),
        (19.60, 1.20, 5.05, 6.65),
    ]
    b.wall("x", bz, X0, X1, PAR_Y, m["brick"], gaps=rear_gaps, thick=T)
    for g in rear_gaps:
        if g[2] > 4.8:
            window(b, "x", bz, -1, g[0], g[2], g[3], g[1], m)
    # Closed steel back service doors on cobbler (+3.4 m, clear under balcony) & video shop (+16.4 m)
    for cdx in (3.40, 16.40):
        b.box((cdx, 1.15, Z0 - 0.03), (1.15, 2.26, 0.06), m["iron"])

    # Stainless takeaway kitchen grease-hood exhaust duct rising up rear wall (-4.40 m) past parapet!
    b.box((-4.40, 5.10, Z0 - 0.28), (0.48, 7.60, 0.48), m["stainless"], solid=True)
    b.box((-4.40, 9.05, Z0 - 0.28), (0.68, 0.34, 0.68), m["stainless"])

    # Rear steel fire-escape balcony at y = 4.20 m (-3.50 .. +4.80 m) & drop stair down to back lane
    b.box((0.65, FL1 - 0.05, Z0 - 0.65), (8.30, 0.10, 1.25), m["iron"], solid=True)
    b.box((0.65, FL1 + 0.50, Z0 - 1.24), (8.30, 1.00, 0.08), m["iron"], solid=True)
    b.beam((4.60, FL1, Z0 - 0.65), (9.20, 0.05, Z0 - 0.65), 0.85, 0.12, m["iron"], solid=True)

    # Back-lane commercial wheelie bins & dumpster corral
    for bx in (-12.20, -10.80, 10.60, 12.10):
        b.box((bx, 0.58, Z0 - 1.10), (1.05, 1.16, 0.84), m["bin_green"], solid=True)
    b.box((-8.60, 0.68, Z0 - 1.35), (1.90, 1.34, 1.25), m["iron"], solid=True)

    # --- 5. Upper Floor Slab (with Central Stairwell Hole), Roof & Parapet Copings ---
    sx0, sx1 = -0.80, 0.80
    sz_start = 4.90
    run_len = FL1 * RUN    # 6.22 m (z = +4.90 -> -1.32 m)
    z_top = sz_start - run_len
    ix0, ix1, iz0, iz1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    for a, c, d, e in ((ix0, sx0 - 0.06, iz0, iz1), (sx1 + 0.06, ix1, iz0, iz1),
                       (sx0 - 0.06, sx1 + 0.06, iz0, z_top - 0.05), (sx0 - 0.06, sx1 + 0.06, sz_start + 0.05, iz1)):
        if c - a > 0.02 and e - d > 0.02:
            b.box(((a + c) / 2.0, FL1 - 0.12, (d + e) / 2.0), (c - a, 0.24, e - d), m["floor_up"], solid=True)

    b.box((0.0, ROOF_Y - 0.15, 0.0), (ix1 - ix0, 0.30, iz1 - iz0), m["roof"], solid=True)
    b.box((0.0, PAR_Y + 0.06, bz), (X1 - X0 + 0.12, 0.12, T + 0.12), m["limestone"])
    for ex_s in (X0 + T / 2.0, X1 - T / 2.0):
        b.box((ex_s, PAR_Y + 0.06, 0.0), (T + 0.12, 0.12, Z1 - Z0 + 0.12), m["limestone"])
    for rx in (-15.0, -5.5, 7.5, 17.5):
        b.box((rx, ROOF_Y + 0.42, -2.50), (1.70, 0.84, 1.35), m["iron"], solid=True)

    # --- 6. Ground-Floor Shop Partitions, Walkable Stair & Distinct Shop Interiors ---
    # Four solid plaster party walls separating the shops & stair hall
    for wx_p in (-11.40, -1.60, 1.60, 9.80):
        b.wall("z", wx_p, iz0, iz1, FL1 - 0.24, m["plaster"], thick=0.22)

    # Walkable Central Stair Flight (x = -0.80 .. +0.80 m, z = +4.90 -> -1.32 m)
    n_st = 23
    for i in range(n_st):
        za = sz_start - run_len * i / n_st
        zb = sz_start - run_len * (i + 1) / n_st
        ty = FL1 * (i + 1) / n_st
        b.box((0.0, ty - 0.09, (za + zb) / 2.0), (1.60, 0.18, za - zb + 0.01), m["wood"])
    b.slab([(sx0, sz_start), (sx1, sz_start), (sx1, z_top), (sx0, z_top)],
           0.0, FL1, m["wood"], solid=True, seen=False,
           top_y=[0.0, 0.0, FL1, FL1], bottom_y=[-0.22, -0.22, FL1 - 0.22, FL1 - 0.22])
    for r_x in (sx0 - 0.08, sx1 + 0.08):
        b.box((r_x, FL1 + 0.50, (z_top + sz_start) / 2.0), (0.08, 1.00, sz_start - z_top), m["iron"], solid=True)

    # Shop 1 Laundry interior (-22.7 .. -11.5): row of washers, back dryer bank, central folding table
    for k in range(5):
        wz = -3.80 + k * 1.85
        b.box((-21.90, 0.52, wz), (0.92, 1.04, 0.86), m["washer_white"], solid=True)
        b.seen.disc((-21.42, -wz, 0.54), 0.24, 0.04, m["iron"], axis="x", sides=10, cap=m["glass"])
    b.box((-17.20, 1.05, -6.70), (5.80, 2.10, 0.96), m["washer_white"], solid=True)
    b.box((-17.20, 0.44, 0.60), (1.20, 0.88, 3.80), m["laundry_blue"], solid=True)

    # Shop 2 Takeaway interior (-11.3 .. -1.7): stainless counter, menu board, waiting bench
    b.box((-6.50, 0.54, -1.20), (6.40, 1.08, 0.80), m["stainless"], solid=True)
    b.box((-6.50, 2.55, -2.10), (5.40, 0.72, 0.08), m["sign_panel"])
    b.box((-9.20, 0.34, 4.80), (2.40, 0.68, 0.56), m["takeaway_red"], solid=True)

    # Shop 3 Shoe repair interior (+1.7 .. +9.7): cobbler counter, finishing lathe & shoe racks
    b.box((6.20, 0.52, 0.20), (0.76, 1.04, 4.20), m["wood"], solid=True)
    b.box((8.60, 0.70, -2.20), (0.85, 1.40, 2.60), m["iron"], solid=True)
    b.box((8.90, 1.00, 3.20), (0.48, 1.95, 3.60), m["cobbler_brown"], solid=True)

    # Shop 4 Video shop interior (+9.9 .. +22.7): checkout counter & three VHS and DVD display islands
    b.box((12.40, 0.50, 3.20), (0.82, 1.00, 2.80), m["video_cobalt"], solid=True)
    for vx in (15.40, 18.20, 20.90):
        b.box((vx, 0.82, -0.60), (0.76, 1.64, 6.20), m["video_cobalt"], solid=True)
        b.box((vx, 1.22, -0.60), (0.84, 0.28, 5.90), m["video_yellow"])

    # --- 7. Upper Corridor & Six Flats Over (y = 4.20 .. 7.30 m) ---
    # Longitudinal apartment corridor walls (z = -2.85 m and z = -1.25 m) with open apartment portals!
    b.wall("x", -1.25, ix0, ix1, ROOF_Y - 0.20, m["plaster"],
           gaps=[(-16.50, 1.15, FL1, FL1 + 2.20), (0.00, 1.90, FL1, FL1 + 2.35), (15.50, 1.15, FL1, FL1 + 2.20)],
           bottom=FL1, thick=0.16)
    b.wall("x", -2.85, ix0, ix1, ROOF_Y - 0.20, m["plaster"],
           gaps=[(-11.00, 1.15, FL1, FL1 + 2.20), (0.00, 1.40, FL1, FL1 + 2.25), (11.00, 1.15, FL1, FL1 + 2.20)],
           bottom=FL1, thick=0.16)
    # Four closed flat doors along corridor (-7.50, +7.50 on front side; -18.0, +18.0 on rear side)
    for dx_f in (-7.50, 7.50):
        b.box((dx_f, FL1 + 1.08, -1.15), (0.98, 2.12, 0.06), m["door"])
    # Cross walls dividing the six upstairs flats
    for fx_div in (-11.40, 9.80):
        b.wall("z", fx_div, -1.25, iz1, ROOF_Y - 0.20, m["plaster"], bottom=FL1, thick=0.16)
        b.wall("z", fx_div, iz0, -2.85, ROOF_Y - 0.20, m["plaster"], bottom=FL1, thick=0.16)

    notes = (
        "Post Street two-storey commercial and apartment block (47.2 x 20.3 m within the 55 x 24 m "
        "plot; parapet 8.37 m, central pediment 9.17 m). Four unequal walkable ground-floor shops: "
        "coin laundry with washers and dryers, takeaway with red awning and rear stainless exhaust "
        "flue, narrow shoe-repair shop with projecting boot bracket, and corner video rental shop "
        "with cobalt-and-yellow fascia and tape racks. Central 1.30 m street door and walkable "
        "stair (34-degree solid ramp) serve six flats upstairs with two front bay windows and a "
        "rear steel fire-escape gallery over the back-lane bin apron. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (54.5, 24.0, 11.5), shots=(("front", 332, 15), ("back", 152, 15)), middle=bl((0.0, 4.1, -0.3)))


if __name__ == "__main__":
    build()
