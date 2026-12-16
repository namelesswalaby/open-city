"""Oxgate Downtown Church (Item 552 / 553): 1890s Brick Gothic Revival Church
(`oxgate_church_brick`, fits downtown church site <= 22 x 27.9 m, corner spire to 45.0 m).

Zero on ground at the middle, front entrance to +Z, walkable nave with pews and raised chancel,
front stone steps (4 x 0.18 m = 0.72 m) with iron handrails, AND a 1:12 concrete/stone ramp
along the East (+X) side clear of all buttresses to an open side nave door (1.60 x 2.45 m),
plus blank roadside notice board (`sign_panel`). No part thinner than 0.03 m.

Run with:  python3 art/build.py oxgate_church_brick
Writes mods/base/models/oxgate_church_brick.glb and art/data/oxgate_church_brick.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c3d32",
    "brick_dark": "#6b2d24",
    "limestone": "#cfc7b6",
    "stone_dark": "#8e887b",
    "slate": "#353c45",
    "slate_dark": "#272c33",
    "glass_blue": "#2e5478",
    "glass_amber": "#cf9434",
    "wood_floor": "#7a593a",
    "pew": "#593822",
    "carpet": "#802424",
    "plaster": "#e8e1d3",
    "iron": "#25282b",
    "brass": "#c9a03a",
    "sign_panel": "#eee8da",
    "door": "#4a2c1c",
    "concrete": "#a5a198",
}

# Compacted to fit downtown church sites (22..30 m wide x 27.9 m deep):
# Nave box: 15.0 m wide x 21.8 m long (x = -7.5..+7.5, z = -11.4..+10.4)
# Corner SW tower: x = -9.9..-4.5 (5.4 m), z = +6.7..+12.1 (5.4 m) -> spire to 45.0 m
# East buttresses max x = +8.32; East 1:12 ramp clear outside at x = +8.45..+9.85 -> total X ~20.4 m (<= 22 m)
# Rear chancel apse z = -13.6..-11.4, front steps to z = +13.34 -> total Z ~26.94 m (<= 27.9 m)
NW, NL = 15.0, 21.8
W, E = -NW / 2.0, NW / 2.0
N, S = -11.40, 10.40
MID_Z = (N + S) / 2.0
T = 0.44
FLOOR_Y = 0.72
EAVES = 8.80
RISE = 7.70  # steep Gothic slate roof ridge at 16.50 m


def add_handrail(b, p0, p1, mat, h=0.95):
    """Build a solid visible railing (posts >= 0.05 m, top & mid rails >= 0.04 m)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    steps = max(2, int(round(dist / 2.0)) + 1)
    for i in range(steps):
        t = i / (steps - 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pz = z0 + (z1 - z0) * t
        b.box((px, py + h / 2.0, pz), (0.06, h, 0.06), mat)


def build():
    oc.reset()
    shiny = ("glass_blue", "glass_amber", "brass")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_church_brick")
    b.first = m["brick"]

    # --- 1. Limestone foundation plinth & oak/carpet nave floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, MID_Z), (NW + 0.30, FLOOR_Y + 0.50, NL + 0.30), m["stone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, MID_Z), (NW + 0.44, 0.12, NL + 0.44), m["limestone"])
    # Chancel apse plinth (-Z = -13.60..-11.40)
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, N - 1.10), (9.00, FLOOR_Y + 0.50, 2.20), m["stone_dark"], solid=True)
    # Interior oak floor + crimson carpet runner
    b.box((0.0, FLOOR_Y + 0.02, MID_Z), (NW - 2 * T, 0.04, NL - 2 * T), m["wood_floor"])
    b.box((0.0, FLOOR_Y + 0.045, MID_Z + 0.40), (2.40, 0.03, NL - 2.60), m["carpet"])

    # --- 2. Lancet side windows helper ---
    WIN_W, WIN_SILL, WIN_HEAD = 1.55, FLOOR_Y + 1.50, FLOOR_Y + 6.40

    def lancet_side(xx, out, z):
        yc, h = (WIN_SILL + WIN_HEAD) / 2.0, WIN_HEAD - WIN_SILL
        face = xx + out * (T / 2.0 + 0.03)
        b.box((xx, yc - 0.45, z), (0.06, h - 0.90, WIN_W), m["glass_blue"])
        b.box((xx, WIN_HEAD - 0.45, z), (0.06, 0.90, WIN_W), m["glass_amber"])
        b.hit((xx, yc, z), (0.16, h, WIN_W))
        # Limestone sill, jamb trim & pointed Gothic hood arch
        b.box((face + out * 0.04, WIN_SILL - 0.09, z), (0.16, 0.18, WIN_W + 0.34), m["limestone"])
        for sgn in (-1, 1):
            b.box((face + out * 0.02, yc, z + sgn * (WIN_W / 2.0 + 0.08)), (0.12, h, 0.16), m["limestone"])
            b.beam((face + out * 0.05, WIN_HEAD - 0.15, z + sgn * (WIN_W / 2.0 + 0.14)),
                   (face + out * 0.05, WIN_HEAD + 0.72, z), 0.14, 0.14, m["limestone"])
        # Stone mullion & transoms (>= 0.06 m)
        b.box((face - out * 0.01, yc, z), (0.06, h, 0.07), m["limestone"])
        for ty in (WIN_SILL + 1.6, WIN_SILL + 3.2, WIN_HEAD - 0.85):
            b.box((face - out * 0.01, ty, z), (0.06, 0.07, WIN_W), m["limestone"])

    # West nave wall (-X): 4 lancets (clear of SW corner tower at z=+6.7..+12.1)
    west_zs = (-8.2, -3.6, 1.0, 4.8)
    b.wall("z", W + T / 2.0, N + T, S - T, EAVES, m["brick"],
           gaps=[(z, WIN_W, WIN_SILL, WIN_HEAD) for z in west_zs], thick=T, bottom=FLOOR_Y)
    for z in west_zs:
        lancet_side(W + T / 2.0, -1, z)

    # East nave wall (+X): 4 lancets + OPEN side ramp door at z = +7.40 (1.60 x 2.45 m)
    east_win_zs = (-8.2, -3.6, 1.0, 4.4)
    east_gaps = [(z, WIN_W, WIN_SILL, WIN_HEAD) for z in east_win_zs] + [(7.40, 1.60, FLOOR_Y, FLOOR_Y + 2.45)]
    b.wall("z", E - T / 2.0, N + T, S - T, EAVES, m["brick"], gaps=east_gaps, thick=T, bottom=FLOOR_Y)
    for z in east_win_zs:
        lancet_side(E - T / 2.0, 1, z)
    # Stone frame around East side door
    b.box((E + 0.04, FLOOR_Y + 2.55, 7.40), (0.18, 0.22, 2.05), m["limestone"])
    for sgn in (-1, 1):
        b.box((E + 0.03, FLOOR_Y + 1.22, 7.40 + sgn * 0.88), (0.14, 2.45, 0.18), m["limestone"])

    # Stepped Gothic brick buttresses GROUNDED to foundation grade (-0.50 m) along both nave sides
    for bz in (-10.2, -5.9, -1.3, 2.8, 5.8):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.38, (-0.50 + 5.20) / 2.0, bz), (0.76, 5.70, 0.68), m["brick_dark"], solid=True)
            b.box((sx + out * 0.41, 5.28, bz), (0.84, 0.18, 0.78), m["limestone"])
            b.box((sx + out * 0.24, (5.36 + EAVES - 0.4) / 2.0, bz), (0.48, EAVES - 5.76, 0.58), m["brick_dark"], solid=True)
            b.box((sx + out * 0.28, EAVES - 0.32, bz), (0.58, 0.18, 0.68), m["limestone"])

    # --- 3. Front Nave Wall (+Z = +14.0): Main Gothic Portal + Triple Lancet Window ---
    FRONT_DOOR_X = 1.40
    FRONT_DOOR_W, FRONT_DOOR_H = 2.40, 3.00
    b.wall("x", S - T / 2.0, W, E, EAVES, m["brick"],
           gaps=[(FRONT_DOOR_X, FRONT_DOOR_W, FLOOR_Y, FLOOR_Y + FRONT_DOOR_H),
                 (FRONT_DOOR_X - 1.50, 1.15, 4.90, 8.20),
                 (FRONT_DOOR_X, 1.45, 4.90, 8.60),
                 (FRONT_DOOR_X + 1.50, 1.15, 4.90, 8.20)],
           thick=T, bottom=FLOOR_Y)
    # Stone Gothic portal surround + pitched stone hood over open front double doors
    for sgn in (-1, 1):
        b.box((FRONT_DOOR_X + sgn * (FRONT_DOOR_W / 2.0 + 0.18), FLOOR_Y + FRONT_DOOR_H / 2.0, S + 0.08),
              (0.36, FRONT_DOOR_H, 0.26), m["limestone"])
        b.beam((FRONT_DOOR_X + sgn * (FRONT_DOOR_W / 2.0 + 0.38), FLOOR_Y + FRONT_DOOR_H + 0.05, S + 0.14),
               (FRONT_DOOR_X, FLOOR_Y + FRONT_DOOR_H + 1.35, S + 0.14), 0.28, 0.28, m["limestone"])
    b.box((FRONT_DOOR_X, FLOOR_Y + FRONT_DOOR_H + 0.12, S + 0.06), (FRONT_DOOR_W + 0.72, 0.26, 0.22), m["limestone"])
    # Swung-open oak double doors inside vestibule
    for sgn in (-1, 1):
        b.box((FRONT_DOOR_X + sgn * (FRONT_DOOR_W / 2.0 - 0.08), FLOOR_Y + FRONT_DOOR_H / 2.0, S - T - 0.56),
              (0.10, FRONT_DOOR_H - 0.10, 1.10), m["door"])
    # Front triple lancet stained glass (crimson + amber + blue)
    for lx, lw, ltop, gmat in (
        (FRONT_DOOR_X - 1.50, 1.15, 8.20, m["glass_blue"]),
        (FRONT_DOOR_X, 1.45, 8.60, m["glass_amber"]),
        (FRONT_DOOR_X + 1.50, 1.15, 8.20, m["glass_blue"]),
    ):
        lh = ltop - 4.90
        b.box((lx, 4.90 + lh / 2.0, S - T / 2.0), (lw, lh, 0.06), gmat)
        b.hit((lx, 4.90 + lh / 2.0, S - T / 2.0), (lw, lh, 0.16))
        b.box((lx, 4.82, S + 0.06), (lw + 0.22, 0.16, 0.18), m["limestone"])
        for sgn in (-1, 1):
            b.beam((lx + sgn * (lw / 2.0 + 0.08), ltop - 0.12, S + 0.07),
                   (lx, ltop + 0.55, S + 0.07), 0.12, 0.12, m["limestone"])

    # --- 4. Rear Chancel Wall (-Z = -11.4) & Projecting Apse (-13.6..-11.4) ---
    b.wall("x", N + T / 2.0, W, E, EAVES, m["brick"],
           gaps=[(0.0, 6.80, FLOOR_Y, 7.60)], thick=T, bottom=FLOOR_Y)
    # Apse walls
    b.box((-4.28, (FLOOR_Y + 7.80) / 2.0, N - 1.10), (T, 7.80 - FLOOR_Y, 2.20), m["brick"], solid=True)
    b.box((4.28, (FLOOR_Y + 7.80) / 2.0, N - 1.10), (T, 7.80 - FLOOR_Y, 2.20), m["brick"], solid=True)
    b.wall("x", N - 2.20 + T / 2.0, -4.50, 4.50, 7.80, m["brick"],
           gaps=[(-2.0, 1.30, 2.80, 6.40), (0.0, 1.60, 2.80, 6.80), (2.0, 1.30, 2.80, 6.40)],
           thick=T, bottom=FLOOR_Y)
    for ax, aw, atop in ((-2.0, 1.30, 6.40), (0.0, 1.60, 6.80), (2.0, 1.30, 6.40)):
        b.box((ax, (2.80 + atop) / 2.0, N - 2.20 + T / 2.0), (aw, atop - 2.80, 0.06), m["glass_amber"])
        b.hit((ax, (2.80 + atop) / 2.0, N - 2.20 + T / 2.0), (aw, atop - 2.80, 0.16))
    b.gable((0.0, 7.80, N - 1.10), (9.00, 2.20), 3.20, m["slate"], ridge="z", ends=m["brick"], solid=True)

    # --- 5. Steep Slate Gable Roof + Brick Gable Ends + Cross Finial ---
    b.gable((0.0, EAVES, MID_Z), (NW, NL), RISE, m["brick"], ridge="z", ends=m["brick"], solid=True)
    ov_x, ov_z = 0.50, 0.45
    y_tip = EAVES - RISE * (ov_x / (NW / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (NW / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.22, y_tip + 0.22, y_tip + 0.22, EAVES + RISE + 0.22] if sgn == 1 else \
               [y_tip + 0.22, EAVES + RISE + 0.22, EAVES + RISE + 0.22, y_tip + 0.22]
        b.slab(pts, y_tip, EAVES + RISE + 0.22, m["slate"], solid=True, bottom_y=[t - 0.22 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.26, MID_Z), (0.34, 0.18, NL + 2 * ov_z), m["slate_dark"])
    # Limestone coping along front gable rakes + roof cross
    for sgn in (-1, 1):
        b.beam((sgn * (NW / 2.0 + 0.25), EAVES - 0.15, S + 0.12),
               (0.0, EAVES + RISE + 0.22, S + 0.12), 0.24, 0.28, m["limestone"])
    b.box((0.0, EAVES + RISE + 1.15, S + 0.10), (0.14, 1.75, 0.14), m["limestone"])
    b.box((0.0, EAVES + RISE + 1.48, S + 0.10), (0.90, 0.14, 0.14), m["limestone"])

    # --- 6. Square SW Corner Tower + Tall Octagonal Spire to 45.0 m! ---
    TCX, TCZ = -7.20, 9.40
    TW = 5.40
    # Lower brick shaft (0 .. 18.0 m) with corner buttresses & limestone belt courses
    b.box((TCX, 9.00, TCZ), (TW, 18.00, TW), m["brick"], solid=True)
    for dx in (-TW / 2.0, TW / 2.0):
        for dz in (-TW / 2.0, TW / 2.0):
            b.box((TCX + dx * 1.06, 9.50, TCZ + dz * 1.06), (0.76, 19.00, 0.76), m["brick_dark"])
    for by in (FLOOR_Y, 8.80, 14.20, 18.00):
        b.box((TCX, by, TCZ), (TW + 0.48, 0.28, TW + 0.48), m["limestone"])
    # Tall brick belfry stage (18.0 .. 25.0 m) with Gothic louvered arches on all 4 faces
    b.box((TCX, 21.50, TCZ), (TW - 0.36, 7.00, TW - 0.36), m["brick"], solid=True)
    for ang_x, ang_z in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        lx = TCX + ang_x * ((TW - 0.36) / 2.0 + 0.04)
        lz = TCZ + ang_z * ((TW - 0.36) / 2.0 + 0.04)
        sz = (2.10, 4.40, 0.14) if ang_z != 0 else (0.14, 4.40, 2.10)
        b.box((lx, 21.60, lz), sz, m["slate_dark"])
        # Louver slats (>= 0.06 m)
        for ly in (19.9, 20.5, 21.1, 21.7, 22.3, 22.9):
            lsz = (1.96, 0.10, 0.18) if ang_z != 0 else (0.18, 0.10, 1.96)
            b.box((lx, ly, lz), lsz, m["limestone"])
    # Belfry cornice & 4 corner limestone pinnacles (25.0 .. 29.5 m)
    b.box((TCX, 25.20, TCZ), (TW + 0.36, 0.48, TW + 0.36), m["limestone"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = TCX + sx * (TW / 2.0 - 0.18), TCZ + sz * (TW / 2.0 - 0.18)
            b.box((px, 26.60, pz), (0.72, 2.60, 0.72), m["limestone"])
            b.seen.lathe((px, -pz), [(27.90, 0.36), (28.80, 0.20), (29.60, 0.0)], 4, m["limestone"])
    # Tall octagonal slate spire (25.4 .. 42.6 m) + copper finial + brass cross reaching 45.0 m!
    b.seen.lathe(
        (TCX, -TCZ),
        [(25.40, 2.55), (29.00, 2.05), (33.60, 1.42), (38.20, 0.78), (41.90, 0.24), (42.60, 0.0)],
        8,
        m["slate"],
    )
    # 4 spire lucarne gables around base of spire
    for ang_x, ang_z in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        b.box((TCX + ang_x * 2.15, 27.20, TCZ + ang_z * 2.15),
              (0.95 if ang_z else 0.70, 2.20, 0.70 if ang_z else 0.95), m["limestone"])
    # Brass finial cross at top (42.6 .. 45.0 m)
    b.box((TCX, 43.80, TCZ), (0.14, 2.40, 0.14), m["brass"])
    b.box((TCX, 44.15, TCZ), (1.10, 0.14, 0.14), m["brass"])

    # --- 7. Front Steps with Handrails (+Z) & 1:12 East Side Ramp CLEAR of Buttresses ---
    # Front stone landing (z = +10.40..+11.90) + 4 steps (0.18 m rise each, 0.36 m deep, nose at +13.34 <= +13.95)
    b.box((FRONT_DOOR_X, FLOOR_Y / 2.0, S + 0.75), (3.60, FLOOR_Y, 1.50), m["stone_dark"], solid=True)
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * 0.18
        if sy > 0.01:
            b.box((FRONT_DOOR_X, sy / 2.0, S + 1.50 + (k + 0.5) * 0.36), (3.60, sy, 0.38), m["limestone"], solid=True)
    for hx in (FRONT_DOOR_X - 1.68, FRONT_DOOR_X + 1.68):
        add_handrail(b, (hx, FLOOR_Y, S + 0.15), (hx, FLOOR_Y, S + 1.45), m["iron"])
        add_handrail(b, (hx, FLOOR_Y, S + 1.45), (hx, 0.04, S + 2.92), m["iron"])

    # East (+X) 1:12 concrete/stone ramp positioned cleanly OUTSIDE East buttresses (buttress max x = E + 0.83 = +8.33):
    # Landing outside East side door (z = +6.20..+8.60, x = +7.50..+9.90, y = 0.72)
    b.box((E + 1.20, FLOOR_Y / 2.0, 7.40), (2.40, FLOOR_Y, 2.40), m["concrete"], solid=True)
    # Ramp run from z = -2.44 (y = 0.0) rising to z = +6.20 (y = 0.72) -> exact 8.64 m = 1:12!
    r_x0, r_x1 = E + 0.95, E + 2.35   # +8.45..+9.85 (0.12 m clear outside every buttress!)
    r_z0, r_z1 = -2.44, 6.20
    pts = [(r_x0, r_z0), (r_x1, r_z0), (r_x1, r_z1), (r_x0, r_z1)]
    b.slab(pts, -0.15, FLOOR_Y, m["concrete"], solid=True,
           bottom_y=[-0.15, -0.15, -0.15, -0.15],
           top_y=[0.02, 0.02, FLOOR_Y, FLOOR_Y])
    # Level bottom landing pad at foot of ramp (z = -3.94..-2.44)
    b.box(((r_x0 + r_x1) / 2.0, -0.05, r_z0 - 0.75), (1.50, 0.14, 1.50), m["concrete"], solid=True)
    # Dual iron handrails along both edges of ramp and landing (clear of buttresses and door!)
    add_handrail(b, (r_x1 - 0.08, 0.02, r_z0), (r_x1 - 0.08, FLOOR_Y, r_z1), m["iron"])
    add_handrail(b, (r_x0 + 0.08, 0.02, r_z0), (r_x0 + 0.08, FLOOR_Y, r_z1), m["iron"])
    add_handrail(b, (E + 2.32, FLOOR_Y, 6.20), (E + 2.32, FLOOR_Y, 8.52), m["iron"])
    add_handrail(b, (E + 0.08, FLOOR_Y, 8.52), (E + 2.32, FLOOR_Y, 8.52), m["iron"])

    # --- 8. Blank Roadside Notice Board (`sign_panel`) by Front Walk (inside z <= +13.95) ---
    SB_X, SB_Z = 5.60, 12.60
    b.box((SB_X, 0.45, SB_Z), (2.10, 0.90, 0.42), m["brick"], solid=True)
    b.box((SB_X, 0.94, SB_Z), (2.22, 0.10, 0.48), m["limestone"])
    b.box((SB_X, 1.56, SB_Z), (1.96, 1.18, 0.20), m["limestone"], solid=True)
    b.box((SB_X, 1.56, SB_Z + 0.11), (1.72, 0.96, 0.04), m["sign_panel"])
    b.box((SB_X, 2.22, SB_Z), (2.18, 0.14, 0.34), m["limestone"])

    # --- 9. Walkable Nave Interior: Pews, Chancel Platform, Altar, Pulpit & Wall Cross ---
    # 7 rows of solid oak pews on both sides of wide 2.40 m central aisle (x = -1.20..+1.20 clear!)
    for row in range(7):
        pz = -5.60 + row * 1.85
        for px in (-3.85, 3.85):
            b.box((px, FLOOR_Y + 0.45, pz), (4.20, 0.08, 0.48), m["pew"], solid=True)
            b.box((px, FLOOR_Y + 0.86, pz + 0.22), (4.20, 0.48, 0.08), m["pew"], solid=True)
            for ex in (-2.06, 2.06):
                b.box((px + ex, FLOOR_Y + 0.56, pz + 0.04), (0.08, 1.12, 0.56), m["pew"])
    # Raised 3-step chancel platform at North (-Z = -11.4..-7.6)
    CH_Y = FLOOR_Y + 0.54
    b.box((0.0, FLOOR_Y + 0.27, -9.80), (NW - 2 * T, 0.54, 4.20), m["wood_floor"], solid=True)
    for k in range(2):
        sy = 0.18 * (2 - k)
        b.box((0.0, FLOOR_Y + sy / 2.0, -7.50 + k * 0.36), (5.20, sy, 0.38), m["wood_floor"], solid=True)
    # Altar table, pulpit & tall brass sanctuary cross
    b.box((0.0, CH_Y + 0.52, N - 0.60), (2.50, 1.04, 1.00), m["pew"], solid=True)
    b.box((0.0, CH_Y + 1.06, N - 0.60), (2.64, 0.06, 1.10), m["plaster"])
    b.box((-3.00, CH_Y + 0.62, -8.80), (1.10, 1.24, 1.10), m["pew"], solid=True)
    b.box((0.0, CH_Y + 3.60, N - 1.65), (0.18, 3.20, 0.12), m["brass"])
    b.box((0.0, CH_Y + 4.10, N - 1.65), (1.70, 0.18, 0.12), m["brass"])
    # Exposed dark timber interior ceiling trusses high overhead
    for tz in (-8.2, -3.6, 1.0, 5.6):
        b.box((0.0, EAVES - 0.15, tz), (NW - 2 * T, 0.30, 0.28), m["pew"])

    notes = (
        "Oxgate Downtown Church: 1890s Brick Gothic Revival (`oxgate_church_brick`, fits downtown "
        "church site <= 22 x 27.9 m, SW corner spire to 45.0 m, front +Z). Steep slate roof, "
        "grounded stepped buttresses, stained-glass lancet windows, blank front notice board "
        "(`sign_panel`), walkable oak-and-carpet nave with 14 pews and 3-step chancel. Accessible "
        "via front stone steps (4 x 0.18 m) with iron handrails at (+1.40, 0.72, +10.40, 2.40 x "
        "3.00 m open door) AND an East 1:12 ramp (8.64 m run, dual iron handrails, clear outside "
        "all buttresses) to an open East side door (+7.50, 0.72, +7.40, 1.60 x 2.45 m). "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_church_brick", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_church_brick", record["size_m"], shots=(("front", 32, 18), ("back", 215, 22)), middle=bl((0.0, 14.0, 0.0)))


if __name__ == "__main__":
    build()
