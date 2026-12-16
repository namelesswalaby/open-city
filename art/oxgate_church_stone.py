"""Oxgate Downtown Church (Item 552 / 553): 1920s Rough Limestone Broad Church
(`oxgate_church_stone`, 24.7 x 26.7 m footprint strictly inside 26 x 27.9 m downtown church site,
24.0 m square battlemented tower, NO spire).

Distinct broad, lower silhouette from `oxgate_church_brick`: rough limestone masonry, huge
circular stained-glass rose window centered over the +Z entrance portico, 24.0 m SE corner
battlemented tower without a spire, blank notice board (`sign_panel`), walkable broad nave
with three pew blocks and organ screen, front stone steps (4 x 0.18 m = 0.72 m) with nosing-
parallel 0.91 m bronze handrails, AND a West (-X) 1:12 ramp (8.64 m run) with full-perimeter
guarded top landing and dual handrails to an open side nave door.

Run with:  python3 art/build.py oxgate_church_stone
Writes mods/base/models/oxgate_church_stone.glb and art/data/oxgate_church_stone.json.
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
    "stone": "#aba598",
    "stone_light": "#cbc5b7",
    "stone_dark": "#807a6f",
    "slate": "#404850",
    "copper": "#527d70",
    "glass_blue": "#315d82",
    "glass_amber": "#d49a3a",
    "glass_gold": "#e0be62",
    "glass_red": "#8f3234",
    "wood_floor": "#826444",
    "pew": "#63442a",
    "carpet": "#334d66",
    "bronze": "#615137",
    "brass": "#c8a23f",
    "sign_panel": "#f0eadc",
    "door": "#523622",
    "concrete": "#9f9b92",
}

# Compacted to fit downtown church sites (22..30 m wide x 27.9 m deep):
# Broad nave: 20.0 m wide x 23.0 m long (x = -10.0..+10.0, z = -13.0..+10.0)
# SE battlemented tower: x = +6.1..+11.9 (5.8 m), z = +5.5..+11.3 (5.8 m) -> flat parapet 24.0 m
# West pilasters max x = -10.66; West 1:12 ramp clear outside at x = -12.25..-10.85 -> total X ~24.6 m (<= 26 m)
# Rear overhang -13.50, front steps nose +13.19 -> total Z ~26.7 m (<= 27.9 m)
NW, NL = 20.0, 23.0
W, E = -NW / 2.0, NW / 2.0
N, S = -13.00, 10.00
MID_Z = (N + S) / 2.0
T = 0.48
FLOOR_Y = 0.72
EAVES = 7.40
RISE = 5.40  # broad lower gable roof ridge at 12.80 m


def add_handrail(b, p0, p1, mat, h=0.91):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    steps = max(2, int(round(dist / 2.0)) + 1)
    for i in range(steps):
        t = i / (steps - 1)
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t),
              (0.06, h, 0.06), mat)


def build():
    oc.reset()
    shiny = ("glass_blue", "glass_amber", "glass_gold", "glass_red", "brass", "copper")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.92) for role, c in COLOURS.items()}
    b = Build("oxgate_church_stone")
    b.first = m["stone"]

    # --- 1. Rough Limestone Foundation Plinth & Broad Nave Floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, MID_Z), (NW + 0.36, FLOOR_Y + 0.50, NL + 0.36), m["stone_dark"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, MID_Z), (NW + 0.52, 0.14, NL + 0.52), m["stone_light"])
    b.box((0.0, FLOOR_Y + 0.02, MID_Z), (NW - 2 * T, 0.04, NL - 2 * T), m["wood_floor"])
    b.box((0.0, FLOOR_Y + 0.045, MID_Z + 0.40), (2.40, 0.03, NL - 2.40), m["carpet"])

    # --- 2. Broad Arched/Paired Side Windows Helper ---
    WIN_W, WIN_SILL, WIN_HEAD = 2.10, FLOOR_Y + 1.50, FLOOR_Y + 5.30

    def stone_window(xx, out, z):
        yc, h = (WIN_SILL + WIN_HEAD) / 2.0, WIN_HEAD - WIN_SILL
        face = xx + out * (T / 2.0 + 0.03)
        b.box((xx, yc - 0.30, z), (0.06, h - 0.60, WIN_W), m["glass_blue"])
        b.box((xx, WIN_HEAD - 0.30, z), (0.06, 0.60, WIN_W), m["glass_amber"])
        b.hit((xx, yc, z), (0.16, h, WIN_W))
        b.box((face + out * 0.04, WIN_SILL - 0.10, z), (0.18, 0.20, WIN_W + 0.38), m["stone_light"])
        b.box((face + out * 0.04, WIN_HEAD + 0.14, z), (0.18, 0.28, WIN_W + 0.42), m["stone_light"])
        for sgn in (-1, 1):
            b.box((face + out * 0.02, yc, z + sgn * (WIN_W / 2.0 + 0.09)), (0.12, h, 0.18), m["stone_light"])
        # Central stone mullion + transom
        b.box((face - out * 0.01, yc, z), (0.08, h, 0.10), m["stone_light"])
        b.box((face - out * 0.01, WIN_SILL + 1.90, z), (0.08, 0.10, WIN_W), m["stone_light"])

    # West wall (-X): 4 broad windows + OPEN side ramp door at z = +6.80 (1.60 x 2.45 m)
    west_win_zs = (-9.8, -5.0, -0.4, 3.6)
    b.wall("z", W + T / 2.0, N + T, S - T, EAVES, m["stone"],
           gaps=[(z, WIN_W, WIN_SILL, WIN_HEAD) for z in west_win_zs] + [(6.80, 1.60, FLOOR_Y, FLOOR_Y + 2.45)],
           thick=T, bottom=FLOOR_Y)
    for z in west_win_zs:
        stone_window(W + T / 2.0, -1, z)
    b.box((W - 0.04, FLOOR_Y + 2.58, 6.80), (0.20, 0.26, 2.10), m["stone_light"])

    # East wall (+X): 4 broad windows (SE corner tower sits at z = +5.5..+11.3)
    east_win_zs = (-9.8, -5.0, -0.4, 3.4)
    b.wall("z", E - T / 2.0, N + T, S - T, EAVES, m["stone"],
           gaps=[(z, WIN_W, WIN_SILL, WIN_HEAD) for z in east_win_zs], thick=T, bottom=FLOOR_Y)
    for z in east_win_zs:
        stone_window(E - T / 2.0, 1, z)

    # Heavy limestone pilasters GROUNDED to foundation grade (-0.50 m) along sides
    for bz in (-11.8, -7.4, -2.7, 1.6, 5.2):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.28, (-0.50 + EAVES - 0.3) / 2.0, bz),
                  (0.56, EAVES + 0.20, 0.82), m["stone_dark"], solid=True)
            b.box((sx + out * 0.32, EAVES - 0.24, bz), (0.64, 0.22, 0.92), m["stone_light"])

    # --- 3. Front Wall (+Z = +14.5): Broad Stone Portico + BIG Circular Rose Window ---
    FRONT_X = -1.20
    DOOR_W, DOOR_H = 2.60, 2.90
    b.wall("x", S - T / 2.0, W, E, EAVES, m["stone"],
           gaps=[(FRONT_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H),
                 (FRONT_X - 3.60, 1.30, FLOOR_Y + 1.4, FLOOR_Y + 4.4),
                 (FRONT_X + 3.60, 1.30, FLOOR_Y + 1.4, FLOOR_Y + 4.4)],
           thick=T, bottom=FLOOR_Y)
    for lx in (FRONT_X - 3.60, FRONT_X + 3.60):
        b.box((lx, FLOOR_Y + 2.90, S - T / 2.0), (1.30, 3.00, 0.06), m["glass_blue"])
        b.hit((lx, FLOOR_Y + 2.90, S - T / 2.0), (1.30, 3.00, 0.16))
        b.box((lx, FLOOR_Y + 1.32, S + 0.06), (1.55, 0.18, 0.18), m["stone_light"])
        b.box((lx, FLOOR_Y + 4.48, S + 0.06), (1.58, 0.20, 0.18), m["stone_light"])
    # Swung-open oak front doors inside vestibule
    for sgn in (-1, 1):
        b.box((FRONT_X + sgn * (DOOR_W / 2.0 - 0.08), FLOOR_Y + DOOR_H / 2.0, S - T - 0.60),
              (0.10, DOOR_H - 0.10, 1.18), m["door"])
    # Projecting stone entrance portico hood (z = +10.0..+11.55) with columns outside step handrails
    b.box((FRONT_X, FLOOR_Y + DOOR_H + 0.42, S + 0.72), (5.60, 0.62, 1.56), m["stone_light"], solid=True)
    for px in (FRONT_X - 2.45, FRONT_X + 2.45):
        b.box((px, FLOOR_Y + (DOOR_H + 0.12) / 2.0, S + 1.25), (0.56, DOOR_H + 0.12, 0.56), m["stone_light"], solid=True)
    # Rear wall (-Z = -13.0) with tall chancel stained-glass triplet
    b.wall("x", N + T / 2.0, W, E, EAVES, m["stone"],
           gaps=[(-2.6, 1.60, 2.40, 6.20), (0.0, 2.00, 2.40, 6.60), (2.6, 1.60, 2.40, 6.20)],
           thick=T, bottom=FLOOR_Y)
    for rx, rw, rtop in ((-2.6, 1.60, 6.20), (0.0, 2.00, 6.60), (2.6, 1.60, 6.20)):
        b.box((rx, (2.40 + rtop) / 2.0, N + T / 2.0), (rw, rtop - 2.40, 0.06), m["glass_gold"])
        b.hit((rx, (2.40 + rtop) / 2.0, N + T / 2.0), (rw, rtop - 2.40, 0.16))

    # --- 4. Broad Lower-Pitched Gable Roof + BIG ROSE WINDOW (4.6 m dia) Over Front Door ---
    b.gable((0.0, EAVES, MID_Z), (NW, NL), RISE, m["stone"], ridge="z", ends=m["stone"], solid=True)
    ov_x, ov_z = 0.55, 0.48
    y_tip = EAVES - RISE * (ov_x / (NW / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (NW / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.24, y_tip + 0.24, y_tip + 0.24, EAVES + RISE + 0.24] if sgn == 1 else \
               [y_tip + 0.24, EAVES + RISE + 0.24, EAVES + RISE + 0.24, y_tip + 0.24]
        b.slab(pts, y_tip, EAVES + RISE + 0.24, m["slate"], solid=True, bottom_y=[t - 0.24 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.28, MID_Z), (0.36, 0.18, NL + 2 * ov_z), m["stone_dark"])
    # Parapet limestone coping along front gable rakes
    for sgn in (-1, 1):
        b.beam((sgn * (NW / 2.0 + 0.25), EAVES - 0.10, S + 0.12),
               (0.0, EAVES + RISE + 0.26, S + 0.12), 0.28, 0.30, m["stone_light"])

    # BIG ROSE WINDOW (4.6 m outer stone ring, stained glass & radial stone tracery spokes!)
    ROSE_X, ROSE_Y, ROSE_Z = FRONT_X, 8.20, S + 0.14
    b.seen.disc((ROSE_X, -ROSE_Z, ROSE_Y), 2.30, 0.28, m["stone_light"], axis="y", sides=20)
    b.seen.disc((ROSE_X, -(ROSE_Z + 0.08), ROSE_Y), 1.98, 0.14, m["glass_blue"], axis="y", sides=20)
    b.seen.disc((ROSE_X, -(ROSE_Z + 0.12), ROSE_Y), 1.32, 0.10, m["glass_red"], axis="y", sides=16)
    b.seen.disc((ROSE_X, -(ROSE_Z + 0.15), ROSE_Y), 0.64, 0.08, m["glass_gold"], axis="y", sides=12)
    # 8 radial stone wheel-tracery spokes (>= 0.08 m thick)
    for k in range(8):
        ang = k * math.pi / 4.0
        b.beam((ROSE_X, ROSE_Y, ROSE_Z + 0.18),
               (ROSE_X + 1.96 * math.cos(ang), ROSE_Y + 1.96 * math.sin(ang), ROSE_Z + 0.18),
               0.08, 0.08, m["stone_light"])

    # --- 5. Square Battlemented SE Corner Tower (24.0 m tall, NO SPIRE!) ---
    TCX, TCZ = 9.00, 8.40
    TW = 5.80
    b.box((TCX, 11.40, TCZ), (TW, 22.80, TW), m["stone"], solid=True)
    # Corner buttresses & limestone string courses
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((TCX + sx * (TW / 2.0 + 0.08), 11.40, TCZ + sz * (TW / 2.0 + 0.08)),
                  (0.84, 22.80, 0.84), m["stone_dark"])
    for by in (FLOOR_Y, 7.40, 15.20, 22.40):
        b.box((TCX, by, TCZ), (TW + 0.46, 0.30, TW + 0.46), m["stone_light"])
    # Upper belfry louvered openings on all 4 sides (y = 16.4..21.2 m)
    for ang_x, ang_z in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        lx = TCX + ang_x * (TW / 2.0 + 0.04)
        lz = TCZ + ang_z * (TW / 2.0 + 0.04)
        sz = (2.60, 4.40, 0.16) if ang_z != 0 else (0.16, 4.40, 2.60)
        b.box((lx, 18.80, lz), sz, m["slate"])
        for ly in (17.1, 17.8, 18.5, 19.2, 19.9, 20.6):
            lsz = (2.42, 0.10, 0.20) if ang_z != 0 else (0.20, 0.10, 2.42)
            b.box((lx, ly, lz), lsz, m["stone_light"])
    # Recessed flat copper roof inside battlements (y = 22.85 m)
    b.box((TCX, 22.85, TCZ), (TW - 0.60, 0.18, TW - 0.60), m["copper"], solid=True)
    # Crenellated stone battlements + 4 square corner turrets topping cleanly at 24.0 m!
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((TCX + sx * (TW / 2.0 - 0.10), 23.40, TCZ + sz * (TW / 2.0 - 0.10)),
                  (1.10, 1.20, 1.10), m["stone_light"], solid=True)
    for off in (-1.45, 0.0, 1.45):
        b.box((TCX + off, 23.35, TCZ + TW / 2.0 - 0.18), (0.82, 1.10, 0.42), m["stone_light"])
        b.box((TCX + off, 23.35, TCZ - TW / 2.0 + 0.18), (0.82, 1.10, 0.42), m["stone_light"])
        b.box((TCX + TW / 2.0 - 0.18, 23.35, TCZ + off), (0.42, 1.10, 0.82), m["stone_light"])
        b.box((TCX - TW / 2.0 + 0.18, 23.35, TCZ + off), (0.42, 1.10, 0.82), m["stone_light"])

    # --- 6. Front Steps (4.16 m wide matching rail span — zero step outside rails!) & West (-X) 1:12 Side Ramp ---
    b.box((FRONT_X, FLOOR_Y / 2.0, S + 0.875), (5.60, FLOOR_Y, 1.75), m["stone_dark"], solid=True)
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * 0.18
        if sy > 0.01:
            b.box((FRONT_X, sy / 2.0, S + 1.75 + (k + 0.5) * 0.36), (4.16, sy, 0.38), m["stone_light"], solid=True)
    # Bronze step handrails at FRONT_X +/- 2.00 (right at outer edges of steps, 0.17 m clear of portico columns, exact 0.91 m parallel to nosings!)
    for hx in (FRONT_X - 2.00, FRONT_X + 2.00):
        add_handrail(b, (hx, FLOOR_Y, S + 0.20), (hx, FLOOR_Y, S + 1.75), m["bronze"])
        add_handrail(b, (hx, FLOOR_Y, S + 1.75), (hx, 0.18, S + 2.84), m["bronze"])

    # West (-X) 1:12 limestone/concrete ramp positioned cleanly OUTSIDE West pilasters (pilaster max x = W - 0.64 = -10.64):
    b.box((W - 1.15, FLOOR_Y / 2.0, 6.80), (2.30, FLOOR_Y, 2.40), m["concrete"], solid=True)
    r_x0, r_x1 = W - 2.25, W - 0.85   # -12.25..-10.85 (0.21 m clear outside every pilaster!)
    r_z0, r_z1 = -3.04, 5.60
    pts = [(r_x0, r_z0), (r_x1, r_z0), (r_x1, r_z1), (r_x0, r_z1)]
    b.slab(pts, -0.15, FLOOR_Y, m["concrete"], solid=True,
           bottom_y=[-0.15, -0.15, -0.15, -0.15],
           top_y=[0.02, 0.02, FLOOR_Y, FLOOR_Y])
    b.box(((r_x0 + r_x1) / 2.0, -0.05, r_z0 - 0.75), (1.50, 0.14, 1.50), m["concrete"], solid=True)
    # Full continuous handrails along ramp & ALL open top-landing edges (North wall-to-ramp gap closed cleanly!)
    add_handrail(b, (r_x0 + 0.08, 0.02, r_z0), (r_x0 + 0.08, FLOOR_Y, r_z1), m["bronze"])
    add_handrail(b, (r_x1 - 0.08, 0.02, r_z0), (r_x1 - 0.08, FLOOR_Y, r_z1), m["bronze"])
    add_handrail(b, (r_x1 - 0.08, FLOOR_Y, r_z1), (W - 0.04, FLOOR_Y, r_z1), m["bronze"])
    add_handrail(b, (r_x0 + 0.08, FLOOR_Y, r_z1), (r_x0 + 0.08, FLOOR_Y, 7.94), m["bronze"])
    add_handrail(b, (r_x0 + 0.08, FLOOR_Y, 7.94), (W - 0.04, FLOOR_Y, 7.94), m["bronze"])

    # --- 7. Blank Limestone Notice Board (`sign_panel`) by Front Walk (inside z <= +13.95) ---
    SB_X, SB_Z = -7.60, 12.10
    b.box((SB_X, 0.45, SB_Z), (2.20, 0.90, 0.46), m["stone_dark"], solid=True)
    b.box((SB_X, 1.54, SB_Z), (2.06, 1.24, 0.24), m["stone_light"], solid=True)
    b.box((SB_X, 1.54, SB_Z + 0.13), (1.80, 0.98, 0.04), m["sign_panel"])
    b.box((SB_X, 2.24, SB_Z), (2.28, 0.16, 0.36), m["stone_light"])

    # --- 8. Walkable Broad Nave Interior: 3 Blocks of Pews, Chancel, Altar & Organ Screen ---
    for row in range(7):
        pz = -6.40 + row * 1.85
        for px, pw in ((-8.10, 1.90), (-3.65, 4.30), (3.65, 4.30), (8.10, 1.90)):
            b.box((px, FLOOR_Y + 0.45, pz), (pw, 0.08, 0.48), m["pew"], solid=True)
            b.box((px, FLOOR_Y + 0.86, pz + 0.22), (pw, 0.48, 0.08), m["pew"], solid=True)
    # Raised 3-step chancel platform (z = -12.5..-8.6)
    CH_Y = FLOOR_Y + 0.54
    b.box((0.0, FLOOR_Y + 0.27, -10.70), (NW - 2 * T, 0.54, 4.20), m["wood_floor"], solid=True)
    for k in range(2):
        sy = 0.18 * (2 - k)
        b.box((0.0, FLOOR_Y + sy / 2.0, -8.40 + k * 0.36), (6.00, sy, 0.38), m["wood_floor"], solid=True)
    b.box((0.0, CH_Y + 0.54, -11.10), (3.00, 1.08, 1.10), m["stone_light"], solid=True)
    b.box((3.60, CH_Y + 0.60, -9.50), (1.10, 1.20, 1.10), m["pew"], solid=True)
    # Brass pipe-organ screen flanking rear chancel
    for ox in (-5.40, 5.40):
        b.box((ox, CH_Y + 1.80, -12.00), (3.20, 3.60, 0.60), m["pew"], solid=True)
        for pk in range(-4, 5):
            ph = 2.60 - abs(pk) * 0.16
            b.box((ox + pk * 0.32, CH_Y + 2.40 + ph / 2.0, -11.68), (0.14, ph, 0.14), m["brass"])
    for tz in (-9.6, -4.8, 0.0, 4.8):
        b.box((0.0, EAVES - 0.16, tz), (NW - 2 * T, 0.32, 0.30), m["pew"])

    notes = (
        "Oxgate Downtown Church: 1920s Rough Limestone Broad Church (`oxgate_church_stone`, fits "
        "downtown church site <= 26 x 27.9 m, 24.0 m square SE battlemented tower with NO spire, "
        "front +Z). Broad lower slate gable roof, grounded side pilasters, prominent 4.6 m circular "
        "stained-glass rose window over the +Z entrance portico, blank front notice board "
        "(`sign_panel`), walkable broad nave with pews and organ pipes. Accessible via front stone "
        "steps (4 x 0.18 m) with bronze handrails clear of portico columns at (-1.20, 0.72, +10.00, "
        "2.60 x 2.90 m open door) AND a West 1:12 ramp (8.64 m run, dual bronze handrails clear "
        "outside all pilasters) to an open West side door (-10.00, 0.72, +6.80, 1.60 x 2.45 m). "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_church_stone", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_church_stone", record["size_m"], shots=(("front", 32, 18), ("back", 215, 22)), middle=bl((0.0, 10.0, 0.0)))


if __name__ == "__main__":
    build()
