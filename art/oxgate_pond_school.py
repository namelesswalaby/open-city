"""Oxgate east side: Pond School, 1956 mid-century modernist elementary (`oxgate_pond_school`).

Fits within the 54 x 34 m Pond Lane plot (built footprint 49.3 x 27.6 m including the cantilevered
Pond Lane bus-loading canopy and rear playground exit apron). Game axes (x east, y up, z south),
front +Z on Pond Lane, zero at ground floor middle.

1950s post-war International-Style school architecture (contrasting with 1990s South-east School):
  * Crisp flat roofs at two horizontal levels with overhanging silver-aluminum fascia eaves (no
    pitched roofs):
      - Low-slung single-storey east classroom bar (x = -4.0 .. +24.0 m, z = -8.5 .. +9.5 m,
        eave 4.25 m) in blonde Roman brick with continuous horizontal aluminum ribbon windows over
        turquoise porcelain-enamel spandrel panels.
      - Cantilevered Pond Lane bus drop-off canopy (+Z, z = +9.5 .. +12.6 m) on V-shaped steel
        pipe struts sheltering a wide step-free 2.20 x 2.50 m open lobby entrance.
      - Off-centre vertical glass-block and blonde-brick entry pylon tower (y = 8.65 m) with blank
        fascia `sign_panel` and steel flagpole at the elbow (x = -4.0 m).
      - Taller clear-span west gymnasium and cafetorium volume (x = -24.0 .. -4.0 m, z = -12.5 ..
        +7.8 m, eave 7.35 m) with high clerestory glazing and northwest brick boiler stack (9.80 m).
  * Walkable interior: terrazzo lobby, main office counter, locker-lined central corridor, two open
    furnishings-filled classrooms with green chalkboards and student desks, maple-floored gymnasium
    with basketball backboards and stage, and open 1.80 x 2.40 m rear playground exit (-Z).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

NAME = "oxgate_pond_school"
COLOURS = {
    "brick_blonde": ("#ccb894", 0.86),
    "brick_base": ("#9a896b", 0.90),
    "spandrel_teal": ("#2b787a", 0.45),
    "alu_silver": ("#c4ccd2", 0.36),
    "steel_dark": ("#32393f", 0.52),
    "bus_yellow": ("#d6a32c", 0.55),
    "glass": ("#7fa3ae", 0.20),
    "glass_block": ("#a8c4cb", 0.34),
    "terrazzo": ("#cfcabe", 0.60),
    "maple_gym": ("#c49e6c", 0.58),
    "plaster": ("#eae5d9", 0.88),
    "chalk_green": ("#2d543e", 0.75),
    "desk_wood": ("#8c6641", 0.70),
    "locker_coral": ("#b85442", 0.55),
    "roof": ("#464a4f", 0.92),
    "concrete": ("#98958d", 0.92),
    "lamp": ("#f5e8ba", 0.25),
    "sign_panel": ("#f2ede0", 0.48),
}

GX0, GX1 = -24.00, -4.00     # 20.00 m west tall gymnasium volume
GZ0, GZ1 = -12.50, 7.80      # 20.30 m gym depth
CX0, CX1 = -4.00, 24.00      # 28.00 m east low-slung classroom wing (total width 48.00 m <= 54 m)
CZ0, CZ1 = -8.50, 9.50       # 18.00 m classroom wing depth (+ bus canopy to +12.60 -> 27.1 m <= 34 m)
T = 0.30
CLASS_Y = 4.20
GYM_Y = 7.30


def _ribbon_bay(b, along, at, out, a0, a1, m):
    """1950s horizontal ribbon classroom window over a turquoise porcelain spandrel panel."""
    mid = (a0 + a1) / 2.0
    w = abs(a1 - a0)
    if along == "x":
        b.box((mid, 0.54, at), (w, 1.08, T - 0.04), m["spandrel_teal"], solid=True)
        b.box((mid, 2.22, at), (w - 0.04, 2.16, 0.06), m["glass"])
        b.hit((mid, 2.22, at), (w, 2.20, 0.12))
        b.box((mid, 1.11, at + out * 0.08), (w + 0.08, 0.08, 0.18), m["alu_silver"])
        b.box((mid, 3.32, at + out * 0.08), (w + 0.08, 0.10, 0.20), m["alu_silver"])
        n_m = max(2, int(w / 1.45))
        for i in range(1, n_m):
            mx = a0 + w * i / n_m
            b.box((mx, 2.22, at + out * 0.06), (0.06, 2.18, 0.14), m["alu_silver"])
    else:
        b.box((at, 0.54, mid), (T - 0.04, 1.08, w), m["spandrel_teal"], solid=True)
        b.box((at, 2.22, mid), (0.06, 2.16, w - 0.04), m["glass"])
        b.hit((at, 2.22, mid), (0.12, 2.20, w))
        b.box((at + out * 0.08, 1.11, mid), (0.18, 0.08, w + 0.08), m["alu_silver"])
        b.box((at + out * 0.08, 3.32, mid), (0.20, 0.10, w + 0.08), m["alu_silver"])
        n_m = max(2, int(w / 1.45))
        for i in range(1, n_m):
            mz = a0 + w * i / n_m
            b.box((at + out * 0.06, 2.22, mz), (0.14, 2.18, 0.06), m["alu_silver"])


def build():
    oc.reset()
    m = {r: oc.mat(r, c, rough=k) for r, (c, k) in COLOURS.items()}
    b = Build(NAME)
    b.first = m["brick_blonde"]

    # --- 1. Two-Wing Footings, Terrazzo & Maple Floors, Bus Walk & Rear Playground Pad ---
    b.box(((GX0 + GX1) / 2.0, -0.80, (GZ0 + GZ1) / 2.0), (GX1 - GX0, 1.60, GZ1 - GZ0), m["brick_base"], solid=True)
    b.box(((CX0 + CX1) / 2.0, -0.80, (CZ0 + CZ1) / 2.0), (CX1 - CX0, 1.60, CZ1 - CZ0), m["brick_base"], solid=True)
    b.box(((GX0 + GX1) / 2.0, 0.02, (GZ0 + GZ1) / 2.0), (GX1 - GX0 - 0.10, 0.04, GZ1 - GZ0 - 0.10), m["maple_gym"], solid=True)
    b.box(((CX0 + CX1) / 2.0, 0.02, (CZ0 + CZ1) / 2.0), (CX1 - CX0 - 0.10, 0.04, CZ1 - CZ0 - 0.10), m["terrazzo"], solid=True)

    # Pond Lane bus-drop sidewalk promenade (+Z) & rear playground concrete apron (-Z)
    b.box((4.60, -0.36, CZ1 + 1.65), (41.20, 0.72, 3.30), m["concrete"], solid=True)
    b.box((1.50, -0.36, CZ0 - 1.25), (16.50, 0.72, 2.50), m["concrete"], solid=True)

    # --- 2. East Single-Storey Mid-Century Classroom Wing (x = -4.0 .. +24.0 m, y = 4.20 m) ---
    cfz = CZ1 - T / 2.0
    cbz = CZ0 + T / 2.0
    # Front wall (+Z): wide 2.20 x 2.52 m open main lobby entrance at x = -0.80 m, plus two 9.6 m ribbon bays!
    b.wall("x", cfz, CX0, CX1, CLASS_Y, m["brick_blonde"],
           gaps=[(-0.80, 2.20, 0.00, 2.52), (6.40, 9.40, 0.00, 3.32), (17.80, 9.40, 0.00, 3.32)], thick=T)
    _ribbon_bay(b, "x", cfz, 1, 1.70, 11.10, m)
    _ribbon_bay(b, "x", cfz, 1, 13.10, 22.50, m)
    # Open aluminum-framed glass entrance doors swung inward at x = -0.80 m
    for sx in (-1.04, 1.04):
        b.box((-0.80 + sx, 1.24, CZ1 - T - 0.45), (0.06, 2.46, 0.88), m["alu_silver"])

    # Cantilevered 1950s Flat Bus-Loop Canopy (+Z: x = -3.80 .. +21.50 m, z = +9.50 .. +12.65 m)
    b.box((8.85, 3.55, CZ1 + 1.58), (25.30, 0.24, 3.16), m["alu_silver"], solid=True)
    b.box((8.85, 3.41, CZ1 + 3.12), (25.34, 0.08, 0.10), m["bus_yellow"])
    # Slender V-shaped steel pipe support struts along the bus walk edge (classic 1950s modernist detail)
    for vx in (-2.40, 3.60, 9.60, 15.60, 20.80):
        b.beam((vx, 0.00, CZ1 + 2.75), (vx - 0.55, 3.45, CZ1 + 2.85), 0.10, 0.10, m["steel_dark"], solid=True)
        b.beam((vx, 0.00, CZ1 + 2.75), (vx + 0.55, 3.45, CZ1 + 2.85), 0.10, 0.10, m["steel_dark"], solid=True)
        b.box((vx, 3.40, CZ1 + 1.55), (0.55, 0.05, 1.80), m["lamp"])

    # Off-Centre Vertical Glass-Block & Blonde-Brick Pylon Tower at Elbow (x = -4.65 .. -2.15 m, y = 8.65 m)
    b.box((-3.40, 4.325, CZ1 - 0.65), (2.50, 8.65, 2.20), m["brick_blonde"], solid=True)
    b.box((-3.40, 5.40, CZ1 + 0.46), (1.35, 5.40, 0.08), m["glass_block"])
    b.box((-3.40, 8.74, CZ1 - 0.65), (2.78, 0.18, 2.48), m["alu_silver"])
    # Projecting mid-century blank school name sign blade anchored to pylon and roof stanchions
    b.box((0.20, 5.18, CZ1 + 0.42), (5.20, 0.86, 0.16), m["spandrel_teal"])
    b.box((0.20, 5.18, CZ1 + 0.53), (4.70, 0.62, 0.06), m["sign_panel"])
    for sx_p in (0.10, 2.35):
        b.box((sx_p, 4.55, CZ1 + 0.42), (0.12, 0.46, 0.12), m["steel_dark"])
    # Grounded blonde-brick flagpole plinth and aluminum flagpole in front court west of the pylon
    b.box((-5.45, -0.20, CZ1 + 1.35), (0.95, 1.04, 0.95), m["brick_base"], solid=True)
    b.box((-5.45, 0.36, CZ1 + 1.35), (1.05, 0.08, 1.05), m["concrete"], solid=True)
    b.seen.lathe((-5.45, -(CZ1 + 1.35)), [(0.40, 0.08), (10.00, 0.045), (10.16, 0.0)], 8, m["alu_silver"])
    b.hit((-5.45, 5.20, CZ1 + 1.35), (0.22, 9.60, 0.22))

    # East outer end wall (+X = +24.00 m) & Rear classroom wall (-Z = -8.50 m, with 1.80 x 2.42 m playground exit!)
    b.wall("z", CX1 - T / 2.0, CZ0, CZ1, CLASS_Y, m["brick_blonde"],
           gaps=[(0.50, 5.20, 1.15, 3.25)], thick=T)
    b.box((CX1 - T / 2.0, 2.20, 0.50), (0.06, 2.08, 5.16), m["glass"])
    b.hit((CX1 - T / 2.0, 2.20, 0.50), (0.12, 2.10, 5.20))

    b.wall("x", cbz, CX0, CX1, CLASS_Y, m["brick_blonde"],
           gaps=[(1.20, 1.80, 0.00, 2.42), (8.20, 8.60, 0.00, 3.32), (18.40, 8.60, 0.00, 3.32)], thick=T)
    _ribbon_bay(b, "x", cbz, -1, 3.90, 12.50, m)
    _ribbon_bay(b, "x", cbz, -1, 14.10, 22.70, m)
    b.box((1.20, 2.62, CZ0 - 0.65), (2.60, 0.16, 1.35), m["alu_silver"], solid=True)

    # Overhanging flat roof slab with wide 0.55 m silver-aluminum fascia eaves over classroom wing!
    b.box(((CX0 + CX1) / 2.0 + 0.25, CLASS_Y + 0.15, (CZ0 + CZ1) / 2.0),
          (CX1 - CX0 + 0.65, 0.30, CZ1 - CZ0 + 1.10), m["roof"], solid=True)
    b.box(((CX0 + CX1) / 2.0 + 0.25, CLASS_Y + 0.16, CZ1 + 0.56), (CX1 - CX0 + 0.70, 0.32, 0.08), m["alu_silver"])
    b.box(((CX0 + CX1) / 2.0 + 0.25, CLASS_Y + 0.16, CZ0 - 0.56), (CX1 - CX0 + 0.70, 0.32, 0.08), m["alu_silver"])
    b.box((CX1 + 0.58, CLASS_Y + 0.16, (CZ0 + CZ1) / 2.0), (0.08, 0.32, CZ1 - CZ0 + 1.16), m["alu_silver"])

    # --- 3. West Clear-Span Gymnasium & Cafetorium Volume (x = -24.0 .. -4.0 m, y = 7.30 m) ---
    gfz = GZ1 - T / 2.0
    gbz = GZ0 + T / 2.0
    gwx = GX0 + T / 2.0
    # South front wall (+Z at GZ1 = +7.80 m): recessed behind pylon, high frosted clerestory band (5.10 .. 6.65 m)
    b.wall("x", gfz, GX0, GX1, GYM_Y, m["brick_blonde"],
           gaps=[(-14.20, 14.80, 5.10, 6.65)], thick=T)
    b.box((-14.20, 5.875, gfz), (14.76, 1.54, 0.08), m["glass_block"], solid=True)
    # Decorative mid-century vertical brick relief pilasters on lower blank gym front wall
    for px in (-21.0, -17.5, -14.0, -10.5, -7.0):
        b.box((px, 2.45, GZ1 + 0.06), (0.36, 4.90, 0.12), m["brick_base"])

    # North rear gym wall (-Z at GZ0 = -12.50 m) & West outer gym wall (-X at GX0 = -24.00 m)
    b.wall("x", gbz, GX0, GX1, GYM_Y, m["brick_blonde"],
           gaps=[(-14.00, 14.40, 5.10, 6.65)], thick=T)
    b.box((-14.00, 5.875, gbz), (14.36, 1.54, 0.08), m["glass_block"], solid=True)

    b.wall("z", gwx, GZ0, GZ1, GYM_Y, m["brick_blonde"],
           gaps=[(-2.35, 1.80, 0.00, 2.40), (-2.35, 12.00, 5.10, 6.65)], thick=T)
    b.box((gwx, 5.875, -2.35), (0.08, 1.54, 11.96), m["glass_block"], solid=True)
    b.box((GX0 - 0.55, 2.55, -2.35), (1.10, 0.14, 2.40), m["alu_silver"], solid=True)

    # East gym step-up wall above the lower classroom roof (x = -4.00 m) & walkable double gym doors below!
    b.wall("z", GX1 - T / 2.0, GZ0, CZ0, GYM_Y, m["brick_blonde"], thick=T)
    b.wall("z", GX1 - T / 2.0, CZ0, GZ1, GYM_Y, m["brick_blonde"], bottom=CLASS_Y, thick=T)
    b.wall("z", GX1 - T / 2.0, CZ0, GZ1, CLASS_Y, m["plaster"],
           gaps=[(0.50, 2.10, 0.00, 2.45)], thick=0.24)

    # Overhanging flat gym roof slab + silver aluminum fascia + northwest square brick boiler stack (9.85 m)
    b.box(((GX0 + GX1) / 2.0, GYM_Y + 0.16, (GZ0 + GZ1) / 2.0),
          (GX1 - GX0 + 1.00, 0.32, GZ1 - GZ0 + 1.00), m["roof"], solid=True)
    for gz_e in (GZ1 + 0.52, GZ0 - 0.52):
        b.box(((GX0 + GX1) / 2.0, GYM_Y + 0.16, gz_e), (GX1 - GX0 + 1.06, 0.34, 0.08), m["alu_silver"])
    for gx_e in (GX0 - 0.52, GX1 + 0.52):
        b.box((gx_e, GYM_Y + 0.16, (GZ0 + GZ1) / 2.0), (0.08, 0.34, GZ1 - GZ0 + 1.06), m["alu_silver"])
    b.box((GX0 + 1.20, 4.92, GZ0 + 1.20), (1.35, 9.84, 1.35), m["brick_base"], solid=True)
    b.box((GX0 + 1.20, 9.92, GZ0 + 1.20), (1.52, 0.16, 1.52), m["alu_silver"])

    # --- 4. Walkable Interior: Central Locker Corridor, Office, Classrooms & Gymnasium ---
    # Wide 3.20 m east-west corridor (z = -1.10 .. +2.10 m) connecting lobby, rear playground door,
    # classrooms, and gymnasium!
    # South corridor wall (z = +2.10 m): open lobby opening (-3.8 .. +1.6), Office window, Classroom 1 & 2 doors!
    b.wall("x", 2.10, 1.60, CX1 - T, CLASS_Y - 0.10, m["plaster"],
           gaps=[(4.20, 1.25, 0.00, 2.28), (11.50, 1.30, 0.00, 2.28), (19.50, 1.30, 0.00, 2.28)], thick=0.18)
    b.wall("z", 7.80, 2.10, CZ1 - T, CLASS_Y - 0.10, m["plaster"], thick=0.18)
    b.wall("z", 15.80, 2.10, CZ1 - T, CLASS_Y - 0.10, m["plaster"], thick=0.18)

    # North corridor wall (z = -1.10 m): open rear exit hall (-0.2 .. +2.6), Classroom 3 & 4 doors!
    b.wall("x", -1.10, 2.60, CX1 - T, CLASS_Y - 0.10, m["plaster"],
           gaps=[(6.20, 1.30, 0.00, 2.28), (16.20, 1.30, 0.00, 2.28)], thick=0.18)
    b.wall("z", 12.80, CZ0 + T, -1.10, CLASS_Y - 0.10, m["plaster"], thick=0.18)

    # Coral-red 1950s steel student locker banks lining the corridor
    for lx_b, l_len in ((7.80, 4.40), (15.50, 5.20)):
        b.box((lx_b, 0.90, 1.82), (l_len, 1.80, 0.38), m["locker_coral"], solid=True)
    b.box((11.20, 0.90, -0.82), (6.40, 1.80, 0.38), m["spandrel_teal"], solid=True)

    # Principal's office counter (x = +4.80, z = +5.20 m) & furnished classrooms (chalkboards + desks!)
    b.box((4.80, 0.52, 5.20), (3.20, 1.04, 0.72), m["desk_wood"], solid=True)
    for cl_x, cl_z, cb_x in ((11.80, 5.80, 7.93), (19.80, 5.80, 15.93), (8.20, -4.80, 12.67)):
        b.box((cb_x, 1.55, cl_z), (0.08, 1.15, 4.20), m["chalk_green"])
        b.box((cl_x - 1.80, 0.38, cl_z + 1.60), (1.35, 0.76, 0.72), m["desk_wood"], solid=True)
        for dx_d in (-0.20, 1.40):
            for dz_d in (-1.40, 0.20):
                b.box((cl_x + dx_d, 0.34, cl_z + dz_d), (0.72, 0.68, 0.56), m["desk_wood"], solid=True)

    # Gymnasium Interior: north raised stage platform (z = -10.80 m) & basketball backboards!
    b.box((-14.00, 0.32, -10.70), (10.60, 0.64, 3.00), m["desk_wood"], solid=True)
    for gz_bb, sgn in ((7.10, -1.0), (-8.80, 1.0)):
        b.box((-14.00, 3.35, gz_bb), (1.80, 1.15, 0.08), m["sign_panel"])
        b.box((-14.00, 2.95, gz_bb + sgn * 0.28), (0.48, 0.06, 0.48), m["locker_coral"])

    notes = (
        "Pond School: 1956 mid-century modernist single-storey elementary school (50.3 x 26.4 m "
        "within the 54 x 34 m Pond Lane plot; classroom flat roof 4.45 m, gymnasium flat roof "
        "7.62 m, glass-block entry pylon 8.83 m, boiler stack 10.00 m). Blonde Roman brick, "
        "continuous aluminum ribbon windows over turquoise porcelain spandrels, cantilevered Pond "
        "Lane bus-loading canopy on V-struts over a 2.20 x 2.52 m open entrance, locker-lined "
        "corridor, open furnished classrooms, clear-span maple gymnasium with stage and "
        "backboards, and 1.80 m rear playground exit. Solid shape: solid-colonly."
    )
    record = oc.export(NAME, [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(NAME, (57.0, 32.0, 12.0), shots=(("front", 328, 16), ("back", 148, 16)), middle=bl((0.0, 3.8, -0.5)))


if __name__ == "__main__":
    build()
