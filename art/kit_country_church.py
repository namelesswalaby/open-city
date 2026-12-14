"""Midwest Kit: white clapboard country church with projecting bell tower, louvered belfry,
octagonal spire steeple, stained-glass windows, and walkable sanctuary with pews.

Run with:  python3 art/build.py kit_country_church
Writes mods/base/models/kit_country_church.glb and art/data/kit_country_church.json.

A classic American Midwest white clapboard country church (10.0 x 16.0 m sanctuary nave plus
3.8 x 2.8 m front bell-tower vestibule; eaves 4.90 m, gable ridge 8.40 m along Z, belfry to
13.2 m, octagonal spire and brass cross to 20.4 m):
  * Weathered fieldstone foundation skirt (-0.50 .. +0.60 m), white clapboard siding broken
    cleanly at every window and doorway, corner trim boards, overhanging dark shingle gable
    roof with recessed clapboard gable ends.
  * Wide front stone steps with iron handrails rising to an open walk-in double entrance
    (1.80 x 2.50 m) beneath a projecting square bell tower, louvered belfry with a hanging
    bronze bell inside, octagonal white spire, and brass cross finial.
  * Four tall pointed-head stained-glass windows down each long side, circular rear gable
    window, and a roadside white-framed notice board beside the front steps (blank face).
  * Walkable interior: hardwood oak floor, crimson carpet central aisle, two blocks of six
    solid oak pews, raised chancel platform with altar table, pulpit, and wall cross.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (bell tower and front
steps face +Z). Zero on ground at grade in the centre of the 10.0 x 16.0 m sanctuary nave.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "clapboard": "#f2efe7",
    "clap_line": "#dcd6c8",
    "trim": "#faf9f5",
    "roof": "#3a3e42",
    "stone": "#8b887f",
    "stone_light": "#a9a59b",
    "glass_blue": "#365c78",
    "glass_amber": "#c79438",
    "glass_dark": "#23333d",
    "wood_floor": "#82613f",
    "pew": "#593b24",
    "carpet": "#7d2724",
    "plaster": "#ede8dc",
    "brass": "#c8a03a",
    "bronze": "#6e5630",
    "iron": "#252729",
    "dark": "#1b1d1f",
}

WX, WZ = 10.0, 16.0                # nave: 10 m wide (X), 16 m long (Z)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.28
FLOOR_Y = 0.60                     # raised floor above stone foundation
EAVES = 4.90
RISE = 3.50                        # ridge at 8.40 m
TOW_W, TOW_D = 3.80, 2.80          # projecting front bell tower (z = +8.0 .. +10.8)
TOW_Z0, TOW_Z1 = S, S + TOW_D
TOW_CZ = (TOW_Z0 + TOW_Z1) / 2


def build():
    oc.reset()
    shiny = ("glass_blue", "glass_amber", "glass_dark", "brass", "bronze")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_country_church")
    b.first = m["clapboard"]

    # --- Fieldstone foundation plinth (-0.50 .. +0.60 m) for nave & front tower ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.16, FLOOR_Y + 0.50, WZ + 0.16), m["stone"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.50) / 2, TOW_CZ), (TOW_W + 0.16, FLOOR_Y + 0.50, TOW_D + 0.16), m["stone"], solid=True)
    # Stone water-table cap ledge
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX + 0.24, 0.08, WZ + 0.24), m["stone_light"])
    # Oak sanctuary floor & crimson carpet central aisle runner
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["wood_floor"])
    b.box((0.0, FLOOR_Y + 0.015, TOW_CZ), (TOW_W - 2 * T, 0.03, TOW_D), m["wood_floor"])
    b.box((0.0, FLOOR_Y + 0.032, 0.40), (1.75, 0.014, WZ - 1.4), m["carpet"])

    # --- Tall church stained-glass window helper (side walls) ---
    WIN_ZS = (-5.25, -1.75, 1.75, 5.25)
    WIN_W, WIN_SILL, WIN_HEAD = 1.25, FLOOR_Y + 1.05, FLOOR_Y + 3.55

    def side_window(xx, out, z):
        yc, h = (WIN_SILL + WIN_HEAD) / 2, WIN_HEAD - WIN_SILL
        face = xx + out * (T / 2 + 0.015)
        # Stained glass pane with blue lower body and warm amber lancet head
        b.box((xx, yc - 0.22, z), (0.05, h - 0.44, WIN_W), m["glass_blue"])
        b.box((xx, WIN_HEAD - 0.22, z), (0.05, 0.44, WIN_W), m["glass_amber"])
        b.hit((xx, yc, z), (0.12, h, WIN_W))
        # White window casing, peaked pediment hood, and leaded mullions
        b.box((face + out * 0.02, WIN_SILL - 0.06, z), (0.10, 0.12, WIN_W + 0.26), m["trim"])
        b.box((face + out * 0.02, WIN_HEAD + 0.08, z), (0.10, 0.16, WIN_W + 0.30), m["trim"])
        for sgn in (-1, 1):
            b.box((face + out * 0.01, yc, z + sgn * (WIN_W / 2 + 0.06)), (0.08, h + 0.04, 0.12), m["trim"])
            b.beam((face + out * 0.03, WIN_HEAD + 0.08, z + sgn * (WIN_W / 2 + 0.12)),
                   (face + out * 0.03, WIN_HEAD + 0.42, z), 0.08, 0.10, m["trim"])
        b.box((face - out * 0.015, yc, z), (0.04, h, 0.05), m["trim"])
        for ry in (WIN_SILL + 0.75, WIN_SILL + 1.50, WIN_HEAD - 0.45):
            b.box((face - out * 0.015, ry, z), (0.04, 0.05, WIN_W), m["trim"])

    # --- Nave exterior walls (FLOOR_Y .. EAVES) ---
    side_gaps = [(z, WIN_W, WIN_SILL, WIN_HEAD) for z in WIN_ZS]
    for xx, out in ((W + T / 2, -1), (E - T / 2, 1)):
        b.wall("z", xx, N + T, S - T, EAVES, m["clapboard"], gaps=side_gaps, thick=T, bottom=FLOOR_Y)
        for z in WIN_ZS:
            side_window(xx, out, z)
    # Front nave wall (+Z = +8.0): open interior archway from vestibule (2.20 x 2.70 m)
    b.wall("x", S - T / 2, W, E, EAVES, m["clapboard"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.70)], thick=T, bottom=FLOOR_Y)
    # Back nave wall (-Z = -8.0): solid chancel wall with shut vestry rear door on west side
    b.wall("x", N + T / 2, W, E, EAVES, m["clapboard"],
           gaps=[(-3.3, 1.05, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((-3.3, FLOOR_Y + 1.075, N + T / 2), (1.05, 2.15, 0.10), m["pew"], solid=True)
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 4.0)
        b.box((-3.3, sy / 2, N - 0.22 - k * 0.28), (1.30, sy + 0.06, 0.30), m["stone_light"], solid=True)

    # Clapboard shadow lines on nave walls (broken cleanly at windows and doors)
    clap_ys = [FLOOR_Y + 0.45 + 0.38 * k for k in range(11) if FLOOR_Y + 0.45 + 0.38 * k < EAVES - 0.25]
    for cy in clap_ys:
        for p0, p1, y0, y1 in wall_pieces(N + 0.20, S - 0.20, cy - 0.01, cy + 0.01, side_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.020, p1 - p0), m["clap_line"])
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.020, p1 - p0), m["clap_line"])
    # White corner trim boards & eave frieze
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.09 if sx == W else -0.09), (FLOOR_Y + EAVES) / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.20, EAVES - FLOOR_Y, 0.06), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), (FLOOR_Y + EAVES) / 2, sz + (0.09 if sz == N else -0.09)),
                  (0.06, EAVES - FLOOR_Y, 0.20), m["trim"])

    # --- Nave recessed clapboard gable ends + overhanging dark shingle gable roof (ridge along Z) ---
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["clapboard"], ridge="z", ends=m["clapboard"], solid=True)
    ov_x, ov_z = 0.48, 0.45
    y_tip = EAVES - RISE * (ov_x / (WX / 2))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.16, y_tip + 0.16, y_tip + 0.16, EAVES + RISE + 0.16] if sgn == 1 else \
               [y_tip + 0.16, EAVES + RISE + 0.16, EAVES + RISE + 0.16, y_tip + 0.16]
        b.slab(pts, y_tip, EAVES + RISE + 0.16, m["roof"], solid=True, bottom_y=[t - 0.16 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.18, 0.0), (0.24, 0.12, WZ + 2 * ov_z + 0.04), m["dark"])
    # Circular stained-glass rose window high in the rear (-Z) gable
    b.seen.disc((0.0, -(N - 0.04), EAVES + 1.65), 0.72, 0.10, m["trim"], axis="y", sides=14)
    b.seen.disc((0.0, -(N - 0.08), EAVES + 1.65), 0.56, 0.08, m["glass_amber"], axis="y", sides=14)

    # --- Projecting front bell tower vestibule & steeple (+Z = +8.0 .. +10.8) ---
    # Lower tower vestibule walls (FLOOR_Y .. 10.60 m)
    DOOR_W, DOOR_H = 1.80, 2.50
    TOW_SHAFT_TOP = 10.40
    b.wall("x", TOW_Z1 - T / 2, -TOW_W / 2, TOW_W / 2, TOW_SHAFT_TOP, m["clapboard"],
           gaps=[(0.0, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H), (0.0, 1.05, 5.40, 7.20)], thick=T, bottom=FLOOR_Y)
    # Upper front tower stained-glass window
    b.box((0.0, 6.30, TOW_Z1 - T / 2), (1.05, 1.80, 0.05), m["glass_amber"])
    b.hit((0.0, 6.30, TOW_Z1 - T / 2), (1.05, 1.80, 0.12))
    b.box((0.0, 6.30, TOW_Z1 + 0.02), (0.05, 1.80, 0.05), m["trim"])
    b.box((0.0, 5.36, TOW_Z1 + 0.03), (1.28, 0.10, 0.10), m["trim"])
    b.box((0.0, 7.26, TOW_Z1 + 0.03), (1.32, 0.14, 0.10), m["trim"])
    # Side walls of projecting bell tower
    for sx in (-TOW_W / 2 + T / 2, TOW_W / 2 - T / 2):
        b.wall("z", sx, TOW_Z0, TOW_Z1 - T, TOW_SHAFT_TOP, m["clapboard"], thick=T, bottom=FLOOR_Y)
    # Rear wall of tower shaft above the nave ridge (closing the square tower cleanly up to 10.4 m)
    b.box((0.0, (EAVES + TOW_SHAFT_TOP) / 2, TOW_Z0 + T / 2), (TOW_W, TOW_SHAFT_TOP - EAVES, T), m["clapboard"], solid=True)
    # Front doorway classical pediment surround & open threshold
    for sgn in (-1, 1):
        b.box((sgn * (DOOR_W / 2 + 0.11), FLOOR_Y + DOOR_H / 2, TOW_Z1 + 0.04), (0.22, DOOR_H, 0.12), m["trim"])
    b.box((0.0, FLOOR_Y + DOOR_H + 0.12, TOW_Z1 + 0.06), (DOOR_W + 0.56, 0.24, 0.16), m["trim"])
    for sgn in (-1, 1):
        b.beam((sgn * (DOOR_W / 2 + 0.28), FLOOR_Y + DOOR_H + 0.24, TOW_Z1 + 0.06),
               (0.0, FLOOR_Y + DOOR_H + 0.85, TOW_Z1 + 0.06), 0.14, 0.16, m["trim"])
    # Wide front stone steps (4 risers) with black iron handrails
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 4.0)
        sz = TOW_Z1 + 0.22 + k * 0.34
        b.box((0.0, sy / 2, sz), (2.55, sy + 0.08, 0.36), m["stone_light"], solid=True)
    for sgn in (-1, 1):
        rx = sgn * 1.18
        b.box((rx, FLOOR_Y + 0.45, TOW_Z1 + 0.12), (0.05, 0.90, 0.05), m["iron"])
        b.box((rx, 0.45, TOW_Z1 + 1.38), (0.05, 0.90, 0.05), m["iron"])
        b.beam((rx, FLOOR_Y + 0.88, TOW_Z1 + 0.12), (rx, 0.88, TOW_Z1 + 1.38), 0.05, 0.05, m["iron"])

    # --- Tower cornice, open louvered belfry with bronze bell, octagonal spire & brass cross ---
    b.box((0.0, TOW_SHAFT_TOP + 0.14, TOW_CZ), (TOW_W + 0.36, 0.28, TOW_D + 0.36), m["trim"], solid=True)
    # Square stepped belfry deck (2.4 x 2.4 m, y = 10.55 .. 13.10 m) centred at (0, TOW_CZ)
    BEL_W = 2.40
    BEL_BOT, BEL_TOP = TOW_SHAFT_TOP + 0.28, 13.10
    # Four white corner posts leaving open arched bell chambers on all 4 faces!
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (BEL_W / 2 - 0.18), (BEL_BOT + BEL_TOP) / 2, TOW_CZ + sz * (BEL_W / 2 - 0.18)),
                  (0.36, BEL_TOP - BEL_BOT, 0.36), m["trim"], solid=True)
    # Low white belfry balustrade skirt & top belfry entablature
    b.box((0.0, BEL_BOT + 0.28, TOW_CZ), (BEL_W + 0.06, 0.56, BEL_W + 0.06), m["trim"])
    b.box((0.0, BEL_TOP + 0.16, TOW_CZ), (BEL_W + 0.36, 0.32, BEL_W + 0.36), m["trim"], solid=True)
    # Hanging bronze bell clearly visible inside the open belfry!
    b.seen.lathe((0.0, -TOW_CZ), [
        (BEL_BOT + 0.88, 0.52), (BEL_BOT + 1.02, 0.46), (BEL_BOT + 1.48, 0.32), (BEL_BOT + 1.72, 0.14),
    ], 12, m["bronze"])
    b.box((0.0, BEL_BOT + 1.82, TOW_CZ), (1.60, 0.14, 0.16), m["pew"])
    # Octagonal white spire tapering from y = 13.42 to 19.35 m
    SPIRE_BASE = BEL_TOP + 0.32
    SPIRE_TIP = 19.35
    b.seen.lathe((0.0, -TOW_CZ), [
        (SPIRE_BASE, 1.18), (SPIRE_BASE + 0.65, 1.06), (SPIRE_TIP, 0.04),
    ], 8, m["clapboard"])
    b.solid.lathe((0.0, -TOW_CZ), [(SPIRE_BASE, 1.10), (SPIRE_TIP, 0.08)], 8, b.first)
    # Gilded brass cross crowning the spire (19.35 .. 20.55 m)
    b.box((0.0, SPIRE_TIP + 0.58, TOW_CZ), (0.09, 1.22, 0.09), m["brass"])
    b.box((0.0, SPIRE_TIP + 0.84, TOW_CZ), (0.76, 0.09, 0.09), m["brass"])

    # --- Walkable sanctuary interior: ceiling, 12 oak pews, chancel platform, altar & pulpit ---
    b.box((0.0, EAVES + 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["plaster"], solid=True)
    # Two rows of 6 solid oak pews flanking the central crimson aisle
    for side in (-1, 1):
        px = side * 2.55
        for k in range(6):
            pz = 5.40 - k * 1.45
            b.box((px, FLOOR_Y + 0.23, pz), (3.10, 0.46, 0.44), m["pew"], solid=True)
            b.box((px, FLOOR_Y + 0.72, pz + 0.22), (3.10, 0.52, 0.08), m["pew"], solid=True)
            for ex in (-1.55, 1.55):
                b.box((px + ex, FLOOR_Y + 0.50, pz + 0.04), (0.08, 0.98, 0.56), m["pew"])
    # Raised chancel platform at north end (z = -7.6 .. -4.8, height +0.38 m)
    CH_Y = FLOOR_Y + 0.38
    b.box((0.0, (FLOOR_Y + CH_Y) / 2, -6.20), (WX - 2 * T, 0.38, 2.80), m["wood_floor"], solid=True)
    # Chancel altar table, timber pulpit, and plain wall cross on north chancel wall
    b.box((0.0, CH_Y + 0.46, -6.40), (2.20, 0.92, 0.85), m["pew"], solid=True)
    b.box((0.0, CH_Y + 0.94, -6.40), (2.30, 0.05, 0.92), m["trim"])
    b.box((-2.20, CH_Y + 0.58, -5.35), (0.90, 1.16, 0.72), m["pew"], solid=True)
    b.box((0.0, CH_Y + 2.35, N + T + 0.04), (0.14, 1.75, 0.08), m["pew"])
    b.box((0.0, CH_Y + 2.68, N + T + 0.04), (1.05, 0.14, 0.08), m["pew"])

    # --- Roadside white-framed church bulletin board beside the front steps (blank dark face) ---
    SX, SZ = 3.10, TOW_Z1 + 0.90
    for dx in (-0.62, 0.62):
        b.box((SX + dx, 1.05, SZ), (0.12, 2.10, 0.12), m["trim"], solid=True)
    b.box((SX, 1.55, SZ), (1.42, 0.96, 0.16), m["trim"], solid=True)
    b.box((SX, 1.55, SZ + 0.085), (1.20, 0.74, 0.02), m["dark"])
    b.gable((SX, 2.04, SZ), (1.62, 0.44), 0.30, m["roof"], ridge="x", ends=m["trim"])

    notes = (
        "Midwest kit white clapboard country church (10.0 x 16.0 m nave plus 3.8 x 2.8 m front "
        "bell tower; eaves 4.90 m, ridge 8.40 m, belfry 13.1 m, octagonal spire and brass cross "
        "to 20.6 m). Fieldstone foundation (-0.50 .. +0.60 m), open walk-in double front entrance "
        "(1.80 x 2.50 m) with stone steps and iron rails, hanging bronze bell in open belfry, "
        "eight stained-glass lancet windows, roadside notice board, and walkable sanctuary with "
        "crimson aisle, 12 oak pews, chancel platform, altar and pulpit. Front faces +Z; zero on "
        "ground at nave centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_country_church", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_country_church", record["size_m"], shots=(("front", 32, 14), ("back", 212, 14)), middle=bl((0, 8.2, 1.2)))


if __name__ == "__main__":
    build()
