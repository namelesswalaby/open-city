"""Midwest Kit: single-storey mid-century brick-and-siding Ranch house with attached two-car
garage, wide front picture window, recessed entry stoop, and rear patio.

Run with:  python3 art/build.py kit_ranch_house
Writes mods/base/models/kit_ranch_house.glb and art/data/kit_ranch_house.json.

A classic American Midwest 1960s ranch house (~17.4 m wide overall x 10.0 m deep, low-slung
eaves 2.85 m, ridge 4.75 m):
  * Main living wing (11.4 x 8.2 m) paired with a projecting east two-car garage wing
    (6.0 x 7.4 m, 4.85 x 2.25 m paneled white sectional door with top windows).
  * Buff-tan brick lower front veneer and built-in flower planter beneath a 2.85 m living-room
    picture window, pale cream-sage horizontal siding, slate-teal shutters, low-pitched
    overhanging gable roof with a broad squat mid-century brick chimney.
  * Sheltered front stoop with wrought-iron porch column and open walk-in front doorway
    (1.12 x 2.15 m), plus an open rear patio doorway (1.80 x 2.15 m) onto a concrete backyard
    patio. Walkable interior with oak floor, living/kitchen partition, and kitchen peninsula.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (garage & front stoop
face +Z). Zero on ground at grade centred on the combined footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "siding": "#e3e0d3",
    "siding_line": "#ccc8b8",
    "brick": "#a67554",
    "brick_dark": "#7d543a",
    "trim": "#f5f3ed",
    "shutter": "#3b565c",
    "roof": "#49443f",
    "concrete": "#9a9890",
    "glass": "#24343d",
    "garage_door": "#efede6",
    "floor": "#8d6b47",
    "plaster": "#ece7dc",
    "counter": "#61564b",
    "iron": "#242628",
    "soil": "#4a3c2e",
    "shrub": "#3f6939",
    "dark": "#1d1f21",
}

# Overall X: -8.6 .. +8.8 (17.4 m). Main living wing: -8.6 .. +2.8 (11.4 m), Garage: +2.8 .. +8.8 (6.0 m)
MW_X0, MW_X1 = -8.60, 2.80
MW_Z0, MW_Z1 = -4.20, 4.00        # 8.2 m deep
GW_X0, GW_X1 = 2.80, 8.80         # 6.0 m wide attached two-car garage
GW_Z0, GW_Z1 = -2.00, 5.40        # projects 1.40 m forward of the main front wall!
T = 0.24
FLOOR_Y = 0.26
EAVES = 2.95
RISE = 1.85                        # gentle ranch pitch (ridge at 4.80 m)


def build():
    oc.reset()
    shiny = ("glass", "garage_door")
    m = {role: oc.mat(role, c, rough=0.36 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_ranch_house")
    b.first = m["siding"]

    # --- Poured concrete slab foundation (-0.45 .. FLOOR_Y) for living wing, garage & front stoop ---
    mw_cx, mw_cz = (MW_X0 + MW_X1) / 2, (MW_Z0 + MW_Z1) / 2
    mw_w, mw_d = MW_X1 - MW_X0, MW_Z1 - MW_Z0
    gw_cx, gw_cz = (GW_X0 + GW_X1) / 2, (GW_Z0 + GW_Z1) / 2
    gw_w, gw_d = GW_X1 - GW_X0, GW_Z1 - GW_Z0
    b.box((mw_cx, (FLOOR_Y - 0.45) / 2, mw_cz), (mw_w + 0.12, FLOOR_Y + 0.45, mw_d + 0.12), m["concrete"], solid=True)
    # Garage floor sits closer to grade (y = 0.08 m) for cars to roll in
    b.box((gw_cx, (0.08 - 0.45) / 2, gw_cz), (gw_w + 0.12, 0.53, gw_d + 0.12), m["concrete"], solid=True)
    # Recessed concrete front entry porch tucked in the L-corner (x = -1.6 .. +2.8, z = +4.0 .. +5.4)
    b.box((0.60, (FLOOR_Y - 0.35) / 2, 4.70), (4.40, FLOOR_Y + 0.35, 1.45), m["concrete"], solid=True)
    b.box((1.10, 0.07, 5.56), (1.75, 0.14, 0.36), m["concrete"], solid=True)       # front step
    # Rear backyard concrete patio (x = -3.8 .. +1.2, z = -6.8 .. -4.2, skirted to -0.40 below grade)
    b.box((-1.30, (0.14 - 0.40) / 2, -5.50), (5.00, 0.54, 2.60), m["concrete"], solid=True)
    # Interior oak floor in living wing
    b.box((mw_cx, FLOOR_Y + 0.012, mw_cz), (mw_w - 2 * T, 0.024, mw_d - 2 * T), m["floor"])

    # --- Window helper ---
    def window(axis, at, out, mid, sill, head, width, shutters=True, panes=2):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.04, face + out * 0.02), (width + 0.18, 0.08, 0.09), m["trim"])
            b.box((mid, head + 0.05, face + out * 0.02), (width + 0.20, 0.10, 0.08), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.04), yc, face + out * 0.01), (0.08, h + 0.04, 0.05), m["trim"])
            if panes == 3:
                for dx in (-width * 0.27, width * 0.27):
                    b.box((mid + dx, yc, face - out * 0.02), (0.05, h, 0.04), m["trim"])
            else:
                b.box((mid, yc, face - out * 0.02), (width, 0.04, 0.04), m["trim"])
                b.box((mid, yc, face - out * 0.02), (0.04, h, 0.04), m["trim"])
            if shutters:
                sw = 0.44
                for sgn in (-1, 1):
                    b.box((mid + sgn * (width / 2 + 0.08 + sw / 2), yc, face + out * 0.02), (sw, h, 0.035), m["shutter"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.02, sill - 0.04, mid), (0.09, 0.08, width + 0.18), m["trim"])
            b.box((face + out * 0.02, head + 0.05, mid), (0.08, 0.10, width + 0.20), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.01, yc, mid + sgn * (width / 2 + 0.04)), (0.05, h + 0.04, 0.08), m["trim"])
            b.box((face - out * 0.02, yc, mid), (0.04, 0.04, width), m["trim"])
            if shutters:
                sw = 0.40
                for sgn in (-1, 1):
                    b.box((face + out * 0.02, yc, mid + sgn * (width / 2 + 0.08 + sw / 2)), (0.035, h, sw), m["shutter"])

    # --- Main living wing walls (FLOOR_Y .. EAVES = 2.95 m) ---
    WIN_SILL, WIN_HEAD = FLOOR_Y + 0.78, FLOOR_Y + 2.15
    # Front wall (+Z = +4.00): left bedroom double window, big 2.85 m picture window, open walk-in front door (1.12 x 2.15)
    f_gaps = [
        (-6.45, 1.35, WIN_SILL, WIN_HEAD),
        (-2.55, 2.85, WIN_SILL, WIN_HEAD),
        (1.10, 1.12, FLOOR_Y, FLOOR_Y + 2.15),
    ]
    b.wall("x", MW_Z1 - T / 2, MW_X0, MW_X1, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    window("x", MW_Z1 - T / 2, 1, -6.45, WIN_SILL, WIN_HEAD, 1.35, shutters=True, panes=2)
    window("x", MW_Z1 - T / 2, 1, -2.55, WIN_SILL, WIN_HEAD, 2.85, shutters=True, panes=3)
    # Front doorway white casing + brick veneer lower half across front living wall (broken at doorway!)
    for sgn in (-1, 1):
        b.box((1.10 + sgn * 0.61, FLOOR_Y + 1.075, MW_Z1 + 0.02), (0.10, 2.15, 0.08), m["trim"])
    b.box((1.10, FLOOR_Y + 2.21, MW_Z1 + 0.02), (1.36, 0.12, 0.08), m["trim"])
    # Buff Norman brick front wainscoting (x = -8.6 .. +0.48) + built-in flower planter under picture window!
    b.box(((-8.60 + 0.48) / 2, FLOOR_Y + 0.38, MW_Z1 + 0.025), (9.08, 0.76, 0.06), m["brick"])
    b.box(((-8.60 + 0.48) / 2, FLOOR_Y + 0.78, MW_Z1 + 0.04), (9.12, 0.08, 0.10), m["concrete"])
    # Brick flower planter box right under the picture window
    b.box((-2.55, 0.42, MW_Z1 + 0.42), (3.10, 0.72, 0.72), m["brick"], solid=True)
    b.box((-2.55, 0.80, MW_Z1 + 0.42), (3.20, 0.08, 0.80), m["concrete"])
    b.box((-2.55, 0.78, MW_Z1 + 0.42), (2.78, 0.04, 0.46), m["soil"])
    for sx in (-3.45, -2.55, -1.65):
        b.box((sx, 0.98, MW_Z1 + 0.42), (0.52, 0.36, 0.42), m["shrub"])

    # Back wall (-Z = -4.20): open rear patio sliding door (1.80 x 2.15 m) + two rear windows
    b_gaps = [
        (-6.20, 1.20, WIN_SILL, WIN_HEAD),
        (-1.30, 1.80, FLOOR_Y, FLOOR_Y + 2.15),
        (1.10, 1.25, WIN_SILL + 0.20, WIN_HEAD),
    ]
    b.wall("x", MW_Z0 + T / 2, MW_X0, MW_X1, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", MW_Z0 + T / 2, -1, -6.20, WIN_SILL, WIN_HEAD, 1.20, shutters=False)
    window("x", MW_Z0 + T / 2, -1, 1.10, WIN_SILL + 0.20, WIN_HEAD, 1.25, shutters=False)
    for sgn in (-1, 1):
        b.box((-1.30 + sgn * 0.94, FLOOR_Y + 1.075, MW_Z0 - 0.02), (0.08, 2.15, 0.08), m["trim"])
    b.box((-1.30, FLOOR_Y + 2.20, MW_Z0 - 0.02), (1.96, 0.10, 0.08), m["trim"])

    # West gable wall (x = -8.60): two small high bedroom windows
    w_gaps = [(-1.75, 1.15, WIN_SILL + 0.25, WIN_HEAD), (1.75, 1.15, WIN_SILL + 0.25, WIN_HEAD)]
    b.wall("z", MW_X0 + T / 2, MW_Z0 + T, MW_Z1 - T, EAVES, m["siding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for z in (-1.75, 1.75):
        window("z", MW_X0 + T / 2, -1, z, WIN_SILL + 0.25, WIN_HEAD, 1.15, shutters=False)
    # East wall of living wing north of garage (z = -4.20 .. -2.00) & shared garage fire-wall
    b.wall("z", MW_X1 - T / 2, MW_Z0 + T, MW_Z1 - T, EAVES, m["siding"],
           gaps=[(0.80, 1.00, FLOOR_Y, FLOOR_Y + 2.10)], thick=T, bottom=FLOOR_Y)

    # --- Attached projecting two-car garage wing (X = +2.80 .. +8.80, Z = -2.00 .. +5.40) ---
    GAR_DOOR_W, GAR_DOOR_H = 4.85, 2.25
    b.wall("x", GW_Z1 - T / 2, GW_X0, GW_X1, EAVES, m["siding"],
           gaps=[(gw_cx, GAR_DOOR_W, 0.08, 0.08 + GAR_DOOR_H)], thick=T, bottom=0.08)
    # Paneled white sectional garage door with horizontal section seams and 4 upper windows
    b.box((gw_cx, 0.08 + GAR_DOOR_H / 2, GW_Z1 - T / 2), (GAR_DOOR_W, GAR_DOOR_H, 0.10), m["garage_door"], solid=True)
    for k in range(1, 4):
        b.box((gw_cx, 0.08 + k * 0.54, GW_Z1 - T / 2 + 0.055), (GAR_DOOR_W - 0.12, 0.025, 0.02), m["siding_line"])
    for k in range(4):
        gx = gw_cx - 1.74 + k * 1.16
        b.box((gx, 0.08 + GAR_DOOR_H - 0.34, GW_Z1 - T / 2 + 0.055), (0.76, 0.32, 0.02), m["glass"])
    # White garage door surround & brick accent piers flanking the garage door
    b.box((gw_cx, 0.08 + GAR_DOOR_H + 0.06, GW_Z1 + 0.02), (GAR_DOOR_W + 0.24, 0.12, 0.08), m["trim"])
    for sx in (GW_X0 + 0.26, GW_X1 - 0.26):
        b.box((sx, 0.08 + 1.15, GW_Z1 + 0.025), (0.52, 2.30, 0.06), m["brick"])
    # Garage east side wall (with rear side yard window), rear north wall, and exposed west wall (+4.0 .. +5.4)
    b.wall("z", GW_X1 - T / 2, GW_Z0 + T, GW_Z1 - T, EAVES, m["siding"],
           gaps=[(0.5, 1.05, 1.15, 2.15)], thick=T, bottom=0.08)
    window("z", GW_X1 - T / 2, 1, 0.5, 1.15, 2.15, 1.05, shutters=False)
    b.wall("x", GW_Z0 + T / 2, GW_X0, GW_X1, EAVES, m["siding"],
           gaps=[(gw_cx, 1.00, 0.08, 2.15)], thick=T, bottom=0.08)
    b.box((gw_cx, 1.115, GW_Z0 + T / 2), (1.00, 2.07, 0.10), m["trim"], solid=True)
    b.wall("z", GW_X0 + T / 2, MW_Z1, GW_Z1 - T, EAVES, m["brick"], thick=T, bottom=0.08)

    # Wrought-iron decorative porch post tucked cleanly under the front porch eave (y = 0.26 .. 2.68)
    PORCH_EAVE_Y = 2.68
    for dx in (-0.09, 0.09):
        b.box((-1.40 + dx, (FLOOR_Y + PORCH_EAVE_Y) / 2, 5.25), (0.035, PORCH_EAVE_Y - FLOOR_Y, 0.035), m["iron"])
    for ky in [FLOOR_Y + 0.36 + 0.44 * k for k in range(5)]:
        b.box((-1.40, ky, 5.25), (0.18, 0.03, 0.03), m["iron"])

    # --- Low-pitched overhanging Midwest ranch roofs (main ridge along X + projecting garage gable along Z) ---
    ov = 0.55
    # Main living wing recessed gable ends + overhanging two-slope roof
    b.gable((mw_cx, EAVES, mw_cz), (mw_w, mw_d), RISE, m["siding"], ridge="x", ends=m["siding"], solid=True)
    y_tip = EAVES - RISE * (ov / (mw_d / 2))
    # Rear slope of main roof
    b.slab(
        [(MW_X0 - ov, MW_Z0 - ov), (MW_X1 + ov, MW_Z0 - ov), (MW_X1 + ov, mw_cz), (MW_X0 - ov, mw_cz)],
        y_tip, EAVES + RISE + 0.16, m["roof"], solid=True,
        bottom_y=[y_tip, y_tip, EAVES + RISE, EAVES + RISE],
        top_y=[y_tip + 0.16, y_tip + 0.16, EAVES + RISE + 0.16, EAVES + RISE + 0.16],
    )
    # Full main front slope down to standard eave line (z = MW_Z1 + ov)
    b.slab(
        [(MW_X0 - ov, mw_cz), (MW_X1 + ov, mw_cz), (MW_X1 + ov, MW_Z1 + ov), (MW_X0 - ov, MW_Z1 + ov)],
        y_tip, EAVES + RISE + 0.16, m["roof"], solid=True,
        bottom_y=[EAVES + RISE, EAVES + RISE, y_tip, y_tip],
        top_y=[EAVES + RISE + 0.16, EAVES + RISE + 0.16, y_tip + 0.16, y_tip + 0.16],
    )
    # Gentle flatter porch roof extension over the recessed front stoop (x = -1.60 .. +2.90, z = +4.00 .. +5.50)
    b.slab(
        [(-1.60, MW_Z1), (MW_X1 + 0.10, MW_Z1), (MW_X1 + 0.10, 5.50), (-1.60, 5.50)],
        PORCH_EAVE_Y, EAVES + 0.16, m["roof"], solid=True,
        bottom_y=[EAVES, EAVES, PORCH_EAVE_Y, PORCH_EAVE_Y],
        top_y=[EAVES + 0.16, EAVES + 0.16, PORCH_EAVE_Y + 0.16, PORCH_EAVE_Y + 0.16],
    )
    b.box((mw_cx, EAVES + RISE + 0.18, mw_cz), (mw_w + 2 * ov, 0.10, 0.22), m["dark"])

    # Projecting garage wing front-facing gable roof (ridge along Z, matching ranch pitch)
    G_RISE = 1.55
    b.gable((gw_cx, EAVES, gw_cz), (gw_w, gw_d), G_RISE, m["siding"], ridge="z", ends=m["siding"], solid=True)
    gy_tip = EAVES - G_RISE * (0.45 / (gw_w / 2))
    for sgn in (-1, 1):
        gx_tip = gw_cx + sgn * (gw_w / 2 + 0.45)
        pts = [(gw_cx, GW_Z0 - 0.45), (gx_tip, GW_Z0 - 0.45), (gx_tip, GW_Z1 + 0.48), (gw_cx, GW_Z1 + 0.48)] if sgn == 1 else \
              [(gx_tip, GW_Z0 - 0.45), (gw_cx, GW_Z0 - 0.45), (gw_cx, GW_Z1 + 0.48), (gx_tip, GW_Z1 + 0.48)]
        tops = [EAVES + G_RISE + 0.16, gy_tip + 0.16, gy_tip + 0.16, EAVES + G_RISE + 0.16] if sgn == 1 else \
               [gy_tip + 0.16, EAVES + G_RISE + 0.16, EAVES + G_RISE + 0.16, gy_tip + 0.16]
        b.slab(pts, gy_tip, EAVES + G_RISE + 0.16, m["roof"], solid=True, bottom_y=[t - 0.16 for t in tops], top_y=tops)
    b.box((gw_cx, EAVES + G_RISE + 0.18, gw_cz), (0.22, 0.10, gw_d + 0.95), m["dark"])

    # Broad squat mid-century brick chimney rising through the main roof slope
    b.box((-3.80, EAVES + RISE + 0.25, -0.50), (1.35, 1.55, 0.72), m["brick"], solid=True)
    b.box((-3.80, EAVES + RISE + 1.04, -0.50), (1.48, 0.10, 0.84), m["concrete"])

    # --- Walkable living-wing interior: ceiling, hallway partition, kitchen peninsula ---
    b.box((mw_cx, EAVES - 0.08, mw_cz), (mw_w - 2 * T, 0.16, mw_d - 2 * T), m["plaster"], solid=True)
    b.wall("z", -4.40, MW_Z0 + T, MW_Z1 - T, EAVES - 0.16, m["plaster"],
           gaps=[(0.2, 1.25, FLOOR_Y, FLOOR_Y + 2.15)], thick=0.16, bottom=FLOOR_Y)
    b.box((0.85, FLOOR_Y + 0.46, -2.20), (2.40, 0.92, 0.72), m["counter"], solid=True)
    b.box((0.85, FLOOR_Y + 0.95, -2.20), (2.50, 0.06, 0.80), m["trim"])

    notes = (
        "Midwest kit single-storey mid-century brick-and-siding Ranch house (17.4 x 12.6 m overall "
        "including rear patio, eaves 2.95 m, ridge 4.80 m): 11.4 x 8.2 m living wing with buff "
        "brick veneer, built-in brick flower planter beneath a 2.85 m picture window, slate-teal "
        "shutters, recessed front entry stoop with wrought-iron column and open walk-in doorway "
        "(1.12 x 2.15 m), projecting 6.0 x 7.4 m attached two-car garage, open rear patio doorway "
        "(1.80 x 2.15 m), squat brick chimney, and walkable interior. Front faces +Z; zero on ground "
        "at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_ranch_house", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_ranch_house", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 2.4, 0.4)))


if __name__ == "__main__":
    build()
