"""Oxgate east side: South-east School, 1990s pitched-roof civic elementary (`oxgate_southeast_school`).

Fits within the 55 x 40 m South-east School plot adjoining the south ballfield shared car park
(built footprint 49.3 x 28.9 m). Game axes (x east, y up, z south), front +Z, zero at ground floor
middle.

1990s postmodern suburban school architecture (contrasting with 1950s flat-roofed Pond School):
  * Warm terracotta-red brick banded with cream split-face masonry courses and topped by pitched
    slate-blue standing-seam metal gable and faceted hip roofs:
      - Two-storey east academic classroom wing (x = -2.0 .. +23.5 m, z = -10.5 .. +9.5 m, eave
        7.60 m, pitched east-west metal gable ridge 10.66 m) with grouped dark-slate vertical
        punched windows, cream precast sills and lintels, and round gable louver vents.
      - Off-centre projecting cross-gable clock portico (+Z at x = +2.20 m) on banded brick piers
        with round school clock face, blank fascia `sign_panel`, and step-free 2.20 x 2.52 m open
        main entrance into a sunlit two-storey stair lobby.
      - Projecting half-octagonal glazed library and media-center rotunda on the front-east (+Z at
        x = +15.00 m) with a five-faceted pitched slate-blue metal hip roof and clerestory cupola.
      - Single-storey tall gabled west multi-purpose commons and cafetorium wing (x = -23.5 ..
        -2.0 m, z = -13.5 .. +7.5 m, eave 5.60 m, north-south ridge 8.36 m) with a covered west
        community entrance (-X, 2.00 x 2.45 m) facing the shared ballfield car park.
  * Walkable two-storey interior: step-free front, west car-park, and north playground entrances;
    1.70 m wide atrium staircase (drawn as 22 treads, solid as a 34-degree ramp); royal-blue
    corridor lockers; walkable library rotunda with radial bookcases; furnished ground- and
    upper-floor classrooms with 1990s dry-erase whiteboards and desks; and cafetorium commons.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_southeast_school"
COLOURS = {
    "brick_terra": ("#b35e46", 0.86),
    "brick_dark": ("#854331", 0.90),
    "cmu_cream": ("#dfd7c5", 0.84),
    "roof_slate": ("#35556e", 0.48),
    "frame_slate": ("#2b3c47", 0.44),
    "glass": ("#7d9faa", 0.20),
    "terrazzo": ("#cfc9bc", 0.62),
    "floor_up": ("#b9ad99", 0.72),
    "carpet_blue": ("#3d5a73", 0.88),
    "plaster": ("#ece7dc", 0.88),
    "locker_blue": ("#2b5582", 0.52),
    "oak_wood": ("#9e7449", 0.68),
    "whiteboard": ("#f2f4f5", 0.35),
    "books_mix": ("#7c3930", 0.78),
    "concrete": ("#97948c", 0.92),
    "lamp": ("#f6e9bb", 0.25),
    "sign_panel": ("#f1eadb", 0.46),
}

WX0, WX1 = -23.50, -2.00     # 21.50 m west tall gabled commons wing
WZ0, WZ1 = -13.50, 7.50      # 21.00 m commons depth (L-stepped north and set back south)
EX0, EX1 = -2.00, 23.50      # 25.50 m east two-storey academic wing
EZ0, EZ1 = -10.50, 9.50      # 20.00 m academic wing depth
T = 0.32
FL1 = 4.00
EAVE2 = 7.60
WEAVE = 5.60
SX0, SX1 = -1.62, 0.08       # 1.70 m wide walkable atrium staircase along west atrium wall
SZ_START = 7.20
RUN = 1.48                   # 34.0 degrees walkable ramp


def _punched_win(b, along, at, out, mid, sill, head, w, m, mullions=1):
    """1990s dark-slate mullioned punched window with cream precast sill and lintel."""
    h = head - sill
    ym = (sill + head) / 2.0
    if along == "x":
        b.box((mid, ym, at), (w - 0.04, h - 0.04, 0.06), m["glass"])
        b.hit((mid, ym, at), (w, h, 0.12))
        b.box((mid, sill - 0.06, at + out * 0.10), (w + 0.20, 0.12, 0.22), m["cmu_cream"])
        b.box((mid, head + 0.10, at + out * 0.09), (w + 0.24, 0.20, 0.18), m["cmu_cream"])
        b.box((mid, ym, at + out * 0.06), (w, 0.06, 0.08), m["frame_slate"])
        for i in range(mullions):
            px = mid - w / 2.0 + w * (i + 1) / (mullions + 1)
            b.box((px, ym, at + out * 0.06), (0.06, h, 0.08), m["frame_slate"])
    else:
        b.box((at, ym, mid), (0.06, h - 0.04, w - 0.04), m["glass"])
        b.hit((at, ym, mid), (0.12, h, w))
        b.box((at + out * 0.10, sill - 0.06, mid), (0.22, 0.12, w + 0.20), m["cmu_cream"])
        b.box((at + out * 0.09, head + 0.10, mid), (0.18, 0.20, w + 0.24), m["cmu_cream"])
        b.box((at + out * 0.06, ym, mid), (0.08, 0.06, w), m["frame_slate"])
        for i in range(mullions):
            pz = mid - w / 2.0 + w * (i + 1) / (mullions + 1)
            b.box((at + out * 0.06, ym, pz), (0.08, h, 0.06), m["frame_slate"])


def _frustum_hip(b, base_ring, y0, y1, cx, cz, scale, mat, solid=True):
    """Closed convex 8-face frustum hip roof or cupola clipped cleanly at z = cz."""
    top_ring = [(cx + (x - cx) * scale, cz + (z - cz) * scale) for x, z in base_ring]
    for part in b._parts(solid, True):
        use_mat = mat if part is b.seen else b.first
        slot = part._slot(use_mat)
        lo = [part._v(*bl((x, y0, z))) for x, z in base_ring]
        hi = [part._v(*bl((x, y1, z))) for x, z in top_ring]
        for ring in (lo[::-1], hi):
            f = part.bm.faces.new(ring)
            f.material_index = slot
        n = len(base_ring)
        for i in range(n):
            j = (i + 1) % n
            f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
            f.material_index = slot


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick_terra"]

    # --- 1. Ground Footings, Walkable Terrazzo Floors, & Paved Entrances ---
    b.box(((WX0 + WX1) / 2.0, -0.80, (WZ0 + WZ1) / 2.0), (WX1 - WX0, 1.60, WZ1 - WZ0), m["brick_dark"], solid=True)
    b.box(((EX0 + EX1) / 2.0, -0.80, (EZ0 + EZ1) / 2.0), (EX1 - EX0, 1.60, EZ1 - EZ0), m["brick_dark"], solid=True)
    b.box(((WX0 + WX1) / 2.0, 0.02, (WZ0 + WZ1) / 2.0), (WX1 - WX0 - 0.10, 0.04, WZ1 - WZ0 - 0.10), m["terrazzo"], solid=True)
    b.box(((EX0 + EX1) / 2.0, 0.02, (EZ0 + EZ1) / 2.0), (EX1 - EX0 - 0.10, 0.04, EZ1 - EZ0 - 0.10), m["terrazzo"], solid=True)

    # Front entry plaza (+Z), West shared ballfield car-park walk (-X), & North playground apron (-Z)
    b.box((2.20, -0.36, EZ1 + 2.05), (14.40, 0.72, 4.10), m["concrete"], solid=True)
    b.box((WX0 - 0.90, -0.36, 0.50), (1.80, 0.72, 10.60), m["concrete"], solid=True)
    b.box((2.20, -0.36, EZ0 - 1.25), (8.40, 0.72, 2.50), m["concrete"], solid=True)

    # --- 2. East Two-Storey Academic Classroom Wing (x = -2.0 .. +23.5 m, y = 0 .. 7.60 m) ---
    efz = EZ1 - T / 2.0
    ebz = EZ0 + T / 2.0
    eex = EX1 - T / 2.0

    # Front wall (+Z): ground main door (x = +2.20, 2.20 x 2.52 m), office window, 8.0 m open
    # rotunda arch (x = +11.0 .. +19.0), corner window, and upper-floor classroom windows!
    front_gaps = [
        (2.20, 2.20, 0.00, 2.52),
        (7.40, 2.40, 1.00, 2.95),
        (15.00, 8.00, 0.00, 3.85),
        (21.35, 1.90, 1.00, 2.95),
        (6.95, 1.65, 5.00, 6.85),
        (9.05, 1.65, 5.00, 6.85),
        (21.35, 2.10, 5.00, 6.85),
    ]
    b.wall("x", efz, EX0, EX1, EAVE2, m["brick_terra"], gaps=front_gaps, thick=T)
    for wx, ww, ws, wh, mul in ((7.40, 2.40, 1.00, 2.95, 2), (21.35, 1.90, 1.00, 2.95, 1),
                                (6.95, 1.65, 5.00, 6.85, 1), (9.05, 1.65, 5.00, 6.85, 1),
                                (21.35, 2.10, 5.00, 6.85, 2)):
        _punched_win(b, "x", efz, 1, wx, ws, wh, ww, m, mullions=mul)
    # Open main entrance glass doors swung inward at x = +2.20 m
    for sx in (-1.04, 1.04):
        b.box((2.20 + sx, 1.24, EZ1 - T - 0.44), (0.06, 2.44, 0.84), m["frame_slate"])

    # Cream split-face masonry banding on front wall (interrupted cleanly at doors and rotunda!)
    for seg_x0, seg_x1 in ((EX0, 1.05), (3.35, 10.65), (19.35, EX1)):
        b.box(((seg_x0 + seg_x1) / 2.0, 0.82, EZ1 + 0.03), (seg_x1 - seg_x0, 0.22, 0.06), m["cmu_cream"])
    for seg_x0, seg_x1 in ((5.30, 10.25), (19.75, EX1)):
        b.box(((seg_x0 + seg_x1) / 2.0, FL1 + 0.02, EZ1 + 0.03), (seg_x1 - seg_x0, 0.26, 0.06), m["cmu_cream"])

    # East 2-Storey Gable End Wall (+X = +23.50 m)
    east_gaps = [
        (5.20, 2.20, 1.00, 2.95), (-0.55, 1.60, 1.00, 2.95), (-6.20, 2.20, 1.00, 2.95),
        (5.20, 2.20, 5.00, 6.85), (-0.55, 1.60, 5.00, 6.85), (-6.20, 2.20, 5.00, 6.85),
    ]
    b.wall("z", eex, EZ0, EZ1, EAVE2, m["brick_terra"], gaps=east_gaps, thick=T)
    for g in east_gaps:
        _punched_win(b, "z", eex, 1, g[0], g[2], g[3], g[1], m, mullions=2 if g[1] > 1.9 else 1)
    b.box((EX1 + 0.03, 0.82, (EZ0 + EZ1) / 2.0), (0.06, 0.22, EZ1 - EZ0), m["cmu_cream"])
    b.box((EX1 + 0.03, FL1 + 0.02, (EZ0 + EZ1) / 2.0), (0.06, 0.26, EZ1 - EZ0), m["cmu_cream"])

    # North Rear 2-Storey Wall (-Z = -10.50 m, with 1.85 x 2.42 m open playground exit at x = +2.20 m)
    rear_gaps = [
        (2.20, 1.85, 0.00, 2.42),
        (7.20, 2.40, 1.00, 2.95), (12.20, 2.40, 1.00, 2.95), (17.60, 2.40, 1.00, 2.95), (21.40, 1.70, 1.00, 2.95),
        (1.80, 2.10, 5.00, 6.85), (7.20, 2.40, 5.00, 6.85), (12.20, 2.40, 5.00, 6.85),
        (17.60, 2.40, 5.00, 6.85), (21.40, 1.70, 5.00, 6.85),
    ]
    b.wall("x", ebz, EX0, EX1, EAVE2, m["brick_terra"], gaps=rear_gaps, thick=T)
    for g in rear_gaps:
        if g[2] > 0.1:
            _punched_win(b, "x", ebz, -1, g[0], g[2], g[3], g[1], m, mullions=2 if g[1] > 1.9 else 1)
    for seg_x0, seg_x1 in ((EX0, 1.22), (3.18, EX1)):
        b.box(((seg_x0 + seg_x1) / 2.0, 0.82, EZ0 - 0.03), (seg_x1 - seg_x0, 0.22, 0.06), m["cmu_cream"])
    b.box(((EX0 + EX1) / 2.0, FL1 + 0.02, EZ0 - 0.03), (EX1 - EX0, 0.26, 0.06), m["cmu_cream"])
    # Pitched slate-blue metal canopy over rear playground door (x = +2.20 m)
    b.box((2.20, 2.66, EZ0 - 0.68), (2.70, 0.14, 1.36), m["cmu_cream"], solid=True)
    b.gable((2.20, 2.74, EZ0 - 0.68), (2.82, 1.44), 0.52, m["roof_slate"], ridge="z", ends=m["cmu_cream"], solid=True)

    # West step-up wall of 2-Storey Wing (x = -2.00 m) + internal Commons fire wall with 2.20 m portal
    ewx = EX0 + T / 2.0
    b.wall("z", ewx, WZ1, EZ1, EAVE2, m["brick_terra"], thick=T)
    b.wall("z", ewx, EZ0, WZ1, EAVE2, m["brick_terra"],
           gaps=[(-4.80, 2.00, 6.00, 7.05), (3.80, 2.00, 6.00, 7.05)], bottom=WEAVE, thick=T)
    for cz_w in (-4.80, 3.80):
        _punched_win(b, "z", ewx, -1, cz_w, 6.00, 7.05, 2.00, m, mullions=1)
    b.wall("z", ewx, EZ0 + T, WZ1 - T, WEAVE, m["plaster"], gaps=[(-2.80, 2.20, 0.00, 2.48)], thick=0.24)

    # Pitched Slate-Blue Standing-Seam Metal Gable Roof over Two-Storey Wing (ridge along X at z = -0.50 m)
    b.gable(((EX0 + EX1) / 2.0, EAVE2, (EZ0 + EZ1) / 2.0), (EX1 - EX0, EZ1 - EZ0), 2.80,
            m["brick_terra"], ridge="x", solid=True)
    # Overhanging sloped roof decks (2 cm clear above brick gable core, 0.48 m gable & 0.55 m eave overhang)
    b.slab([(EX0 - 0.48, -0.50), (EX1 + 0.48, -0.50), (EX1 + 0.48, EZ1 + 0.55), (EX0 - 0.48, EZ1 + 0.55)],
           7.46, 10.64, m["roof_slate"], solid=True,
           bottom_y=[10.42, 10.42, 7.46, 7.46], top_y=[10.64, 10.64, 7.68, 7.68])
    b.slab([(EX0 - 0.48, EZ0 - 0.55), (EX1 + 0.48, EZ0 - 0.55), (EX1 + 0.48, -0.52), (EX0 - 0.48, -0.52)],
           7.46, 10.63, m["roof_slate"], solid=True,
           bottom_y=[7.46, 7.46, 10.41, 10.41], top_y=[7.68, 7.68, 10.63, 10.63])
    b.box(((EX0 + EX1) / 2.0, 10.62, -0.51), (EX1 - EX0 + 1.00, 0.14, 0.42), m["roof_slate"])
    # Cream eave fascia strips + round gable louver vents on east and west gable peaks
    b.box(((EX0 + EX1) / 2.0, 7.56, EZ1 + 0.52), (EX1 - EX0 + 0.96, 0.18, 0.08), m["cmu_cream"])
    b.box(((EX0 + EX1) / 2.0, 7.56, EZ0 - 0.52), (EX1 - EX0 + 0.96, 0.18, 0.08), m["cmu_cream"])
    for gx_v, sgn in ((EX1 + 0.04, 1.0), (EX0 - 0.04, -1.0)):
        b.seen.disc((gx_v, 0.50, 8.85), 0.56, 0.08, m["cmu_cream"], axis="x", sides=12)
        b.seen.disc((gx_v + sgn * 0.04, 0.50, 8.85), 0.42, 0.06, m["frame_slate"], axis="x", sides=12)

    # --- 3. Projecting Cross-Gable Front Clock Portico (+Z at x = +2.20 m) ---
    for px_p in (-0.45, 4.85):
        b.box((px_p, 0.55, EZ1 + 2.65), (0.76, 1.10, 0.76), m["cmu_cream"], solid=True)
        b.box((px_p, 2.65, EZ1 + 2.65), (0.66, 3.10, 0.66), m["brick_terra"], solid=True)
        b.box((px_p, 4.28, EZ1 + 2.65), (0.76, 0.18, 0.76), m["cmu_cream"], solid=True)
    # Portico soffit ceiling, cream entablature, blank school sign panel, and recessed entry lamps
    b.box((2.20, 4.52, EZ1 + 1.55), (6.20, 0.32, 3.10), m["cmu_cream"], solid=True)
    b.box((2.20, 4.54, EZ1 + 3.14), (4.20, 0.50, 0.06), m["sign_panel"])
    for lx_p in (0.90, 3.50):
        b.box((lx_p, 4.34, EZ1 + 1.55), (0.55, 0.05, 1.10), m["lamp"])
    # Portico brick pediment + overhanging slate-blue pitched gable roof + round school clock!
    b.gable((2.20, 4.68, EZ1 + 1.55), (6.00, 3.10), 1.75, m["brick_terra"], ridge="z", solid=True)
    b.slab([(-1.18, EZ1 + 0.02), (2.19, EZ1 + 0.02), (2.19, EZ1 + 3.35), (-1.18, EZ1 + 3.35)],
           4.52, 6.64, m["roof_slate"], solid=True,
           bottom_y=[4.52, 6.45, 6.45, 4.52], top_y=[4.72, 6.65, 6.65, 4.72])
    b.slab([(2.21, EZ1 + 0.02), (5.58, EZ1 + 0.02), (5.58, EZ1 + 3.35), (2.21, EZ1 + 3.35)],
           4.52, 6.64, m["roof_slate"], solid=True,
           bottom_y=[6.45, 4.52, 4.52, 6.45], top_y=[6.65, 4.72, 4.72, 6.65])
    b.box((2.20, 6.63, EZ1 + 1.68), (0.36, 0.12, 3.36), m["roof_slate"])
    b.seen.disc((2.20, -(EZ1 + 3.14), 5.42), 0.48, 0.08, m["frame_slate"], axis="y", sides=14)
    b.seen.disc((2.20, -(EZ1 + 3.19), 5.42), 0.38, 0.05, m["sign_panel"], axis="y", sides=14)
    b.box((2.20, 5.54, EZ1 + 3.23), (0.04, 0.24, 0.03), m["frame_slate"])
    b.box((2.30, 5.42, EZ1 + 3.23), (0.20, 0.04, 0.03), m["frame_slate"])

    #Grounded flagpole on cream masonry plinth east of the entry plaza
    b.box((6.20, -0.20, EZ1 + 3.25), (0.92, 1.04, 0.92), m["cmu_cream"], solid=True)
    b.seen.lathe((6.20, -(EZ1 + 3.25)), [(0.34, 0.08), (10.10, 0.045), (10.26, 0.0)], 8, m["frame_slate"])
    b.hit((6.20, 5.20, EZ1 + 3.25), (0.22, 9.80, 0.22))

    # --- 4. Projecting Half-Octagonal Library & Media-Center Rotunda (+Z at x = +15.00 m) ---
    rot_pts = [
        (10.84, 9.52),
        (10.84, 12.02),
        (13.28, 14.46),
        (16.72, 14.46),
        (19.16, 12.02),
        (19.16, 9.52),
    ]
    b.slab(rot_pts, -1.60, 0.00, m["brick_dark"], solid=True)
    b.slab([(10.98, 9.53), (10.98, 11.96), (13.34, 14.32), (16.66, 14.32), (19.02, 11.96), (19.02, 9.53)],
           0.00, 0.045, m["carpet_blue"], solid=True)

    for i in range(len(rot_pts) - 1):
        ax, az = rot_pts[i]
        bx_p, bz_p = rot_pts[i + 1]
        mx_f, mz_f = (ax + bx_p) / 2.0, (az + bz_p) / 2.0
        b.beam((ax, 0.48, az), (bx_p, 0.48, bz_p), 0.28, 0.96, m["cmu_cream"], solid=True)
        b.beam((ax, 4.00, az), (bx_p, 4.00, bz_p), 0.28, 1.10, m["brick_terra"], solid=True)
        b.beam((ax, 2.20, az), (bx_p, 2.20, bz_p), 0.06, 2.44, m["glass"])
        b.beam((ax, 2.20, az), (bx_p, 2.20, bz_p), 0.14, 2.48, m["glass"], solid=True, seen=False)
        b.beam((ax, 0.98, az), (bx_p, 0.98, bz_p), 0.36, 0.10, m["cmu_cream"])
        b.beam((ax, 3.44, az), (bx_p, 3.44, bz_p), 0.36, 0.12, m["cmu_cream"])
        b.box((mx_f, 2.20, mz_f), (0.12, 2.46, 0.12), m["frame_slate"])
    for cx_p, cz_p in rot_pts[1:-1]:
        b.box((cx_p, 2.28, cz_p), (0.42, 4.56, 0.42), m["brick_terra"], solid=True)

    # Overhanging cream soffit + 5-faceted pitched slate-blue hip roof + glazed clerestory cupola!
    eave_pts = [
        (10.42, 9.46),
        (10.42, 12.20),
        (13.10, 14.88),
        (16.90, 14.88),
        (19.58, 12.20),
        (19.58, 9.46),
    ]
    b.slab(eave_pts, 4.56, 4.76, m["cmu_cream"], solid=True)
    _frustum_hip(b, eave_pts, 4.78, 6.36, 15.00, 9.46, 0.25, m["roof_slate"], solid=True)
    cup_pts = [(15.00 + (x - 15.00) * 0.23, 9.46 + (z - 9.46) * 0.23) for x, z in eave_pts]
    _frustum_hip(b, cup_pts, 6.38, 6.94, 15.00, 9.46, 1.00, m["glass"], solid=True)
    cap_pts = [(15.00 + (x - 15.00) * 0.27, 9.46 + (z - 9.46) * 0.27) for x, z in eave_pts]
    _frustum_hip(b, cap_pts, 6.96, 7.42, 15.00, 9.46, 0.06, m["roof_slate"], solid=True)

    # --- 5. West Single-Storey Tall Gabled Commons & Ballfield Car-Park Wing ---
    wfz = WZ1 - T / 2.0
    wbz = WZ0 + T / 2.0
    wwx = WX0 + T / 2.0

    # South front gable wall (+Z = +7.50 m) & North rear gable wall (-Z = -13.50 m)
    w_front_gaps = [(-18.20, 2.20, 1.05, 3.85), (-12.75, 2.80, 1.05, 4.25), (-7.30, 2.20, 1.05, 3.85)]
    b.wall("x", wfz, WX0, WX1, WEAVE, m["brick_terra"], gaps=w_front_gaps, thick=T)
    for g in w_front_gaps:
        _punched_win(b, "x", wfz, 1, g[0], g[2], g[3], g[1], m, mullions=2)
    b.box(((WX0 + WX1) / 2.0, 0.82, WZ1 + 0.03), (WX1 - WX0, 0.22, 0.06), m["cmu_cream"])
    b.box(((WX0 + WX1) / 2.0, 4.55, WZ1 + 0.03), (WX1 - WX0, 0.22, 0.06), m["cmu_cream"])

    w_rear_gaps = [(-18.00, 2.20, 1.15, 3.85), (-12.75, 2.60, 1.15, 3.85), (-7.50, 2.20, 1.15, 3.85)]
    b.wall("x", wbz, WX0, WX1, WEAVE, m["brick_terra"], gaps=w_rear_gaps, thick=T)
    for g in w_rear_gaps:
        _punched_win(b, "x", wbz, -1, g[0], g[2], g[3], g[1], m, mullions=2)
    b.box(((WX0 + WX1) / 2.0, 0.82, WZ0 - 0.03), (WX1 - WX0, 0.22, 0.06), m["cmu_cream"])

    # Short exposed north-east cheek wall of Commons (x = -2.00 m, z = -13.50 .. -10.50 m)
    b.wall("z", WX1 - T / 2.0, WZ0, EZ0, WEAVE, m["brick_terra"], thick=T)

    # West outer wall (-X = -23.50 m) facing the shared South Ballfield Car Park:
    # Open 2.00 x 2.45 m community entrance at z = +0.50 m + side windows + pitched gable canopy!
    w_side_gaps = [(-8.20, 2.40, 1.15, 3.60), (0.50, 2.00, 0.00, 2.45), (4.60, 1.80, 1.15, 3.60)]
    b.wall("z", wwx, WZ0, WZ1, WEAVE, m["brick_terra"], gaps=w_side_gaps, thick=T)
    for g in w_side_gaps:
        if g[2] > 0.1:
            _punched_win(b, "z", wwx, -1, g[0], g[2], g[3], g[1], m, mullions=1)
    for seg_z0, seg_z1 in ((WZ0, -0.55), (1.55, WZ1)):
        b.box((WX0 - 0.03, 0.82, (seg_z0 + seg_z1) / 2.0), (0.06, 0.22, seg_z1 - seg_z0), m["cmu_cream"])
    for sz_d in (-0.94, 0.94):
        b.box((WX0 + T + 0.42, 1.20, 0.50 + sz_d), (0.80, 2.38, 0.06), m["frame_slate"])

    # Pitched west ballfield car-park canopy (x = -25.15 .. -23.50 m, z = -1.40 .. +2.40 m) + bike rack
    for pz_c in (-1.10, 2.10):
        b.box((WX0 - 1.40, 1.62, pz_c), (0.20, 3.24, 0.20), m["frame_slate"], solid=True)
    b.box((WX0 - 0.82, 3.30, 0.50), (1.66, 0.16, 3.80), m["cmu_cream"], solid=True)
    b.gable((WX0 - 0.84, 3.38, 0.50), (1.72, 3.92), 0.78, m["roof_slate"], ridge="x", ends=m["cmu_cream"], solid=True)
    for bx_r in range(5):
        b.box((WX0 - 0.95, 0.42, 3.40 + bx_r * 0.42), (0.72, 0.84, 0.06), m["frame_slate"], solid=True)

    # North-South Pitched Slate-Blue Metal Gable Roof over West Commons (ridge along Z at x = -12.75 m)
    b.gable(((WX0 + WX1) / 2.0, WEAVE, (WZ0 + WZ1) / 2.0), (WX1 - WX0, WZ1 - WZ0), 2.55,
            m["brick_terra"], ridge="z", solid=True)
    b.slab([(WX0 - 0.52, WZ0 - 0.48), (-12.76, WZ0 - 0.48), (-12.76, WZ1 + 0.48), (WX0 - 0.52, WZ1 + 0.48)],
           5.48, 8.38, m["roof_slate"], solid=True,
           bottom_y=[5.48, 8.17, 8.17, 5.48], top_y=[5.70, 8.39, 8.39, 5.70])
    b.slab([(-12.74, WZ0 - 0.48), (WX1 + 0.14, WZ0 - 0.48), (WX1 + 0.14, WZ1 + 0.48), (-12.74, WZ1 + 0.48)],
           5.56, 8.38, m["roof_slate"], solid=True,
           bottom_y=[8.17, 5.56, 5.56, 8.17], top_y=[8.39, 5.78, 5.78, 8.39])
    b.box((-12.75, 8.37, (WZ0 + WZ1) / 2.0), (0.40, 0.13, WZ1 - WZ0 + 1.00), m["roof_slate"])
    b.box((WX0 - 0.50, 5.58, (WZ0 + WZ1) / 2.0), (0.08, 0.18, WZ1 - WZ0 + 0.96), m["cmu_cream"])
    for gz_v, sgn in ((WZ1 + 0.04, 1.0), (WZ0 - 0.04, -1.0)):
        b.seen.disc((-12.75, -gz_v, 6.85), 0.52, 0.08, m["cmu_cream"], axis="y", sides=12)
        b.seen.disc((-12.75, -(gz_v + sgn * 0.04), 6.85), 0.38, 0.06, m["frame_slate"], axis="y", sides=12)

    # --- 6. Walkable Two-Storey Interior: Upper Slab, Atrium Staircase, Lockers & Classrooms ---
    run_len = FL1 * RUN           # 5.92 m (from z = +7.20 north to z_top = +1.28 m)
    z_top = SZ_START - run_len
    ix0, ix1, iz0, iz1 = EX0 + T, EX1 - T, EZ0 + T, EZ1 - T
    hx0, hx1, hz0, hz1 = ix0, SX1 + 0.06, z_top - 0.05, SZ_START + 0.06
    for a, c, d, e in ((hx1, ix1, iz0, iz1), (hx0, hx1, iz0, hz0), (hx0, hx1, hz1, iz1)):
        if c - a > 0.02 and e - d > 0.02:
            b.box(((a + c) / 2.0, FL1 - 0.12, (d + e) / 2.0), (c - a, 0.24, e - d), m["floor_up"], solid=True)

    # Second-floor ceiling slab at y = EAVE2 - 0.12
    b.box(((ix0 + ix1) / 2.0, EAVE2 - 0.12, (iz0 + iz1) / 2.0), (ix1 - ix0, 0.24, iz1 - iz0), m["plaster"], solid=True)

    # Walkable 22-step main atrium staircase (x = -1.62 .. +0.08 m, z = +7.20 -> +1.28 m)
    n_steps = 22
    for i in range(n_steps):
        za = SZ_START - run_len * i / n_steps
        zb = SZ_START - run_len * (i + 1) / n_steps
        top_y = FL1 * (i + 1) / n_steps
        b.box(((SX0 + SX1) / 2.0, top_y - 0.09, (za + zb) / 2.0), (SX1 - SX0, 0.18, za - zb + 0.01), m["oak_wood"])
    b.slab([(SX0, SZ_START), (SX1, SZ_START), (SX1, z_top), (SX0, z_top)],
           0.0, FL1, m["oak_wood"], solid=True, seen=False,
           top_y=[0.0, 0.0, FL1, FL1], bottom_y=[-0.22, -0.22, FL1 - 0.22, FL1 - 0.22])
    # Solid dark-slate stairwell guardrails on upper landing (east & south of cutout; north is open!)
    b.box((hx1 + 0.05, FL1 + 0.52, (hz0 + hz1) / 2.0), (0.10, 1.04, hz1 - hz0), m["frame_slate"], solid=True)
    b.box(((hx0 + hx1) / 2.0, FL1 + 0.52, hz1 + 0.05), (hx1 - hx0 + 0.10, 1.04, 0.10), m["frame_slate"], solid=True)

    # Ground-Floor Corridor (z = -2.20 .. +1.10 m): Office, Open Library Rotunda & Classrooms
    b.wall("x", 1.10, 4.40, ix1, FL1 - 0.24, m["plaster"],
           gaps=[(6.20, 1.30, 0.00, 2.28), (15.00, 7.20, 0.00, 3.30), (20.80, 1.30, 0.00, 2.28)], thick=0.18)
    b.wall("z", 10.65, 1.10, iz1, FL1 - 0.24, m["plaster"], thick=0.18)
    b.wall("z", 19.35, 1.10, iz1, FL1 - 0.24, m["plaster"], thick=0.18)
    b.wall("x", -2.20, 4.40, ix1, FL1 - 0.24, m["plaster"],
           gaps=[(7.80, 1.30, 0.00, 2.28), (17.20, 1.30, 0.00, 2.28)], thick=0.18)
    b.wall("z", 13.60, iz0, -2.20, FL1 - 0.24, m["plaster"], thick=0.18)

    # Upper-Floor Corridor (z = -2.20 .. +1.10 m) & Three Walkable Upper Classrooms
    b.wall("x", 1.10, 1.80, ix1, EAVE2 - 0.24, m["plaster"],
           gaps=[(7.20, 1.30, FL1, FL1 + 2.28), (17.80, 1.30, FL1, FL1 + 2.28)], bottom=FL1, thick=0.18)
    b.wall("z", 12.80, 1.10, iz1, EAVE2 - 0.24, m["plaster"], bottom=FL1, thick=0.18)
    b.wall("x", -2.20, 0.60, ix1, EAVE2 - 0.24, m["plaster"],
           gaps=[(5.60, 1.30, FL1, FL1 + 2.28), (16.60, 1.30, FL1, FL1 + 2.28)], bottom=FL1, thick=0.18)
    b.wall("z", 11.80, iz0, -2.20, EAVE2 - 0.24, m["plaster"], bottom=FL1, thick=0.18)

    # Royal-blue 1990s student locker banks on ground and upper corridors
    for fy in (0.0, FL1):
        b.box((11.80, fy + 0.90, -1.92), (5.40, 1.80, 0.38), m["locker_blue"], solid=True)
        b.box((9.20, fy + 0.90, 0.82), (2.40, 1.80, 0.38), m["locker_blue"], solid=True)

    # Library Rotunda Interior: Circulation Desk, Radial Oak Bookcases & Reading Tables
    b.box((13.10, 0.52, 6.20), (2.40, 1.04, 0.76), m["oak_wood"], solid=True)
    for bx_lib, bz_lib in ((12.10, 10.60), (17.90, 10.60)):
        b.box((bx_lib, 0.82, bz_lib), (0.52, 1.64, 2.80), m["oak_wood"], solid=True)
        b.box((bx_lib, 0.95, bz_lib), (0.56, 1.18, 2.50), m["books_mix"])
    for tz_lib in (8.80, 12.10):
        b.box((15.00, 0.38, tz_lib), (2.10, 0.76, 1.05), m["oak_wood"], solid=True)

    # Furnished Ground & Upper Classrooms: 1990s Dry-Erase Whiteboards + Student Desks
    for fy, cx_c, cz_c, wb_x in (
        (0.0, 9.20, -6.20, 13.47),
        (0.0, 18.20, -6.20, 13.73),
        (FL1, 6.40, -6.20, 11.67),
        (FL1, 17.40, -6.20, 11.93),
        (FL1, 18.20, 5.40, 12.93),
    ):
        b.box((wb_x, fy + 1.55, cz_c), (0.06, 1.16, 4.20), m["whiteboard"])
        for dx_d in (-1.30, 0.70):
            for dz_d in (-1.30, 0.50):
                b.box((cx_c + dx_d, fy + 0.36, cz_c + dz_d), (0.76, 0.72, 0.58), m["oak_wood"], solid=True)

    # West Cafetorium & Multi-Purpose Commons Interior: North Stage & Folding Cafeteria Tables
    b.box((-12.75, 0.32, -11.40), (10.20, 0.64, 3.20), m["oak_wood"], solid=True)
    for tx_c in (-16.80, -11.20):
        for tz_c in (-4.80, 1.20):
            b.box((tx_c, 0.38, tz_c), (3.20, 0.76, 0.95), m["oak_wood"], solid=True)

    notes = (
        "South-east School: 1990s postmodern pitched-roof elementary school (49.3 x 28.9 m within "
        "the 55 x 40 m South-east School plot adjoining the shared ballfield car park; two-storey "
        "east academic wing ridge 10.69 m, west gabled commons ridge 8.43 m, front clock portico "
        "6.69 m, octagonal library cupola 7.42 m). Warm terracotta brick with cream split-face "
        "masonry banding, pitched slate-blue standing-seam metal roofs, step-free 2.20 m front, "
        "2.00 m west car-park, and 1.85 m north playground entrances, walkable 1.70 m atrium "
        "staircase to upstairs classrooms, engaged octagonal glazed library rotunda, royal-blue "
        "lockers, and cafetorium commons. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (59.0, 34.0, 13.0), shots=(("front", 328, 17), ("back", 148, 17)), middle=bl((-0.5, 4.4, 0.0)))


if __name__ == "__main__":
    build()
