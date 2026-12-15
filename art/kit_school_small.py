"""Midwest Kit: two-storey brick neighbourhood elementary school (54.00 x 37.00 m),
street front entrance, rear yard entrance, walkable corridor & gym hall, game-painted `trim` and `door`.

Run with:  python3 art/build.py kit_school_small
Writes mods/base/models/kit_school_small.glb and art/data/kit_school_small.json.

A classic 1920s Midwest brick ward / neighbourhood elementary school (T-plan inside exact 54 x 37 m):
  * Front two-storey classroom bar (54.00 m wide along X by 16.00 m deep, z = +0.50 .. +16.50)
    with a projecting Indiana-limestone central street entrance pavilion (+Z = +18.50) and 4
    walkable stone steps up to floor level (0.72 m).
  * Rear gymnasium / assembly hall wing (26.00 m wide by 19.00 m deep, z = -18.50 .. +0.50) with
    a direct walk-in rear yard doorway (-Z = -18.50) and 4 walkable concrete steps to the schoolyard,
    plus a brick boiler chimney stack on its west side.
  * Warm red-orange school brick on a rusticated limestone plinth, Indiana limestone belt courses
    and window lintels, wide banks of tall multi-pane classroom windows, blank carved limestone
    name tablet (`sign_panel`) over the front door, central roof bell cupola, and flat roof behind
    masonry parapets.
  * Walkable ground floor: terrazzo front foyer and full-length classroom corridor lined with
    lockers and classroom doors leading straight through a maple-floored gymnasium/assembly hall
    out to the rear playground yard door.
  * Game-painted roles: `trim` and `door` (brick, limestone, glass keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (street front faces +Z,
schoolyard door faces -Z). Zero on ground at the centre of the 54.00 x 37.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Fixed masonry / glazing / interior roles
    "brick": "#9a4b38",
    "brick_dark": "#75382a",
    "limestone": "#d6cfc0",
    "limestone_light": "#e5e0d4",
    "glass": "#243540",
    "sign_panel": "#ece6d8",
    "roof": "#3f4347",
    "slate": "#3b434b",
    "concrete": "#929088",
    "terrazzo": "#dad4c7",
    "maple": "#b58b52",
    "plaster": "#ebe6da",
    "locker": "#52635c",
    "brass": "#c89f42",
    "dark": "#1b1d1f",
    # Game-painted roles for shopfronts & schools
    "trim": "#29463c",
    "door": "#642a22",
}

WX, WZ = 54.00, 37.00
W, E = -WX / 2, WX / 2             # -27.00 .. +27.00
N, S = -WZ / 2, WZ / 2             # -18.50 .. +18.50
BAR_N, BAR_S = 0.50, 16.50         # Main 2-storey classroom bar (54 x 16 m)
GYM_W, GYM_E = -13.00, 13.00       # Rear gym/assembly wing (26 x 19 m, z = -18.50 .. +0.50)
T = 0.42

FLOOR_Y = 0.72                     # 4 risers x 0.18 m
FLOOR2_Y = 4.72
ROOF_Y = 8.72
PARAPET_Y = 9.55
GYM_ROOF_Y = 7.40
GYM_PARAPET_Y = 8.15


def _class_bank_ns(b, m, x, z_face, sgn, y0, y1, w=4.40, solid_glass=True):
    """Wide triple classroom window bank with limestone sill/lintel and painted `trim` mullions."""
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2)), (w, h, 0.06), m["glass"])
    if solid_glass:
        b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.24, 0.16, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.12, z_face + sgn * 0.06), (w + 0.28, 0.24, 0.16), m["limestone_light"])
    # Painted `trim` outer sash rails & vertical classroom mullions (3 tall lights)
    for mx in (-w / 3, w / 3):
        b.box((x + mx, yc, z_face - sgn * 0.07), (0.12, h, 0.08), m["trim"])
    b.box((x, yc, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])
    b.box((x, y0 + 0.04, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])
    b.box((x, y1 - 0.04, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])


def _class_bank_ew(b, m, z, x_face, sgn, y0, y1, w=3.20, solid_glass=True):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face - sgn * (T / 2), yc, z), (0.06, h, w), m["glass"])
    if solid_glass:
        b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.07, y0 - 0.08, z), (0.18, 0.16, w + 0.24), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.12, z), (0.16, 0.24, w + 0.28), m["limestone_light"])
    for mz in (-w / 3, w / 3):
        b.box((x_face - sgn * 0.07, yc, z + mz), (0.08, h, 0.10), m["trim"])
    b.box((x_face - sgn * 0.07, yc, z), (0.07, 0.08, w), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.28 if role in ("glass", "brass", "terrazzo", "maple") else 0.88)
         for role, c in COLOURS.items()}
    b = Build("kit_school_small")
    b.first = m["brick"]

    # --- Raised Limestone Plinth Foundations (-0.45 .. +0.72 m) & Floors ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, (BAR_N + BAR_S) / 2), (WX, FLOOR_Y + 0.45, BAR_S - BAR_N), m["limestone"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.45) / 2, (N + 1.20 + BAR_N) / 2), (GYM_E - GYM_W, FLOOR_Y + 0.45, BAR_N - (N + 1.20)),
          m["limestone"], solid=True)
    # Front terrazzo foyer & corridor floor + rear maple gymnasium floor
    b.box((0.0, FLOOR_Y + 0.015, (BAR_N + BAR_S) / 2), (WX - 2 * T, 0.03, BAR_S - BAR_N - 2 * T), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, (N + 1.20 + BAR_N) / 2), (GYM_E - GYM_W - 2 * T, 0.03, BAR_N - (N + 1.20) - T), m["maple"])

    # --- Main Two-Storey Classroom Bar (54 x 16 m, z = +0.50 .. +16.50) ---
    # South Street Facade (z = +16.50): central open street entrance (2.80 x 2.70 m) + 6 wide classroom banks per floor!
    front_banks = (-22.0, -15.6, -9.2, 9.2, 15.6, 22.0)
    b.wall("x", BAR_S - T / 2, W, E, FLOOR2_Y, m["brick"],
           gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.70), (0.0, 2.80, FLOOR_Y + 2.95, FLOOR_Y + 3.55)] +
                [(x, 4.40, 1.55, 4.05) for x in front_banks],
           thick=T, bottom=FLOOR_Y)
    b.wall("x", BAR_S - T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(0.0, 3.40, 5.55, 8.05)] + [(x, 4.40, 5.55, 8.05) for x in front_banks],
           thick=T, bottom=FLOOR2_Y)
    for ux in front_banks:
        _class_bank_ns(b, m, ux, BAR_S, 1, 1.55, 4.05, solid_glass=True)
        _class_bank_ns(b, m, ux, BAR_S, 1, 5.55, 8.05, solid_glass=False)
    _class_bank_ns(b, m, 0.0, BAR_S, 1, 5.55, 8.05, w=3.40, solid_glass=False)

    # Projecting Indiana Limestone Front Street Portal & 4 Walkable Steps (reaches exact z = +18.50!)
    # Shallow limestone porch frame (z = 16.50 .. 17.30) + 4 steps (0.30 m tread x 4 = 1.20 m -> z = 18.50!)
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 16.90), (6.40, FLOOR_Y + 0.45, 0.80), m["limestone"], solid=True)
    for k in range(4):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, 17.30 + k * 0.30 + 0.15), (4.80, st, 0.30), m["limestone_light"], solid=True)
    for sx in (-2.75, 2.75):
        b.box((sx, 0.56, 17.90), (0.62, 1.12, 1.20), m["limestone"], solid=True)
        b.box((sx, 1.18, 17.90), (0.72, 0.12, 1.30), m["limestone_light"])
    # Classical limestone entrance surround & blank school-name tablet (`sign_panel`)
    b.box((-2.25, 4.80, BAR_S + 0.18), (1.10, 8.20, 0.44), m["limestone_light"], solid=True)
    b.box((2.25, 4.80, BAR_S + 0.18), (1.10, 8.20, 0.44), m["limestone_light"], solid=True)
    b.box((0.0, 4.78, BAR_S + 0.20), (5.80, 0.90, 0.48), m["limestone_light"])
    b.box((0.0, 4.78, BAR_S + 0.44), (4.60, 0.56, 0.08), m["sign_panel"])       # BLANK school name tablet!
    b.box((0.0, 9.45, BAR_S + 0.22), (6.40, 0.72, 0.54), m["limestone_light"])
    # Painted `trim` transom bar & swung-in painted double `door` leaves inside front entrance
    b.box((0.0, FLOOR_Y + 2.82, BAR_S - 0.08), (2.92, 0.22, 0.24), m["trim"], solid=True)
    b.box((0.0, FLOOR_Y + 3.25, BAR_S - T / 2), (2.80, 0.60, 0.06), m["glass"])
    for ds in (-1, 1):
        b.box((ds * 1.32, FLOOR_Y + 1.32, BAR_S - T - 0.65), (0.07, 2.62, 1.24), m["door"])

    # North Wall of Classroom Bar (z = +0.50): flanking wings outside the central gym wing (-27..-13 & +13..+27)
    back_banks = (-22.0, -16.8, 16.8, 22.0)
    for x0, x1, bks in ((W, GYM_W, (-22.0, -16.8)), (GYM_E, E, (16.8, 22.0))):
        b.wall("x", BAR_N + T / 2, x0, x1, FLOOR2_Y, m["brick"],
               gaps=[(x, 3.80, 1.55, 4.05) for x in bks], thick=T, bottom=FLOOR_Y)
        b.wall("x", BAR_N + T / 2, x0, x1, PARAPET_Y, m["brick"],
               gaps=[(x, 3.80, 5.55, 8.05) for x in bks], thick=T, bottom=FLOOR2_Y)
        for ux in bks:
            _class_bank_ns(b, m, ux, BAR_N, -1, 1.55, 4.05, w=3.80, solid_glass=True)
            _class_bank_ns(b, m, ux, BAR_N, -1, 5.55, 8.05, w=3.80, solid_glass=False)
    # Upper back wall of classroom bar above gym roof (z = +0.50, x = -13..+13, y = 4.72 .. 9.55)
    b.wall("x", BAR_N + T / 2, GYM_W, GYM_E, PARAPET_Y, m["brick"],
           gaps=[(x, 3.80, 5.55, 8.05) for x in (-8.0, 0.0, 8.0)], thick=T, bottom=FLOOR2_Y)
    for ux in (-8.0, 0.0, 8.0):
        _class_bank_ns(b, m, ux, BAR_N, -1, 5.55, 8.05, w=3.80, solid_glass=False)

    # West (-27.0) and East (+27.0) End Walls of Classroom Bar
    end_zs = (5.20, 11.80)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), BAR_N, BAR_S, FLOOR2_Y, m["brick"],
               gaps=[(z, 3.20, 1.55, 4.05) for z in end_zs], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2), BAR_N, BAR_S, PARAPET_Y, m["brick"],
               gaps=[(z, 3.20, 5.55, 8.05) for z in end_zs], thick=T, bottom=FLOOR2_Y)
        for uz in end_zs:
            _class_bank_ew(b, m, uz, xf, sgn, 1.55, 4.05, solid_glass=True)
            _class_bank_ew(b, m, uz, xf, sgn, 5.55, 8.05, solid_glass=False)

    # Classroom Bar Limestone Belt Course, Painted `trim` Cornice Band, Perimeter Coping & Flat Roof
    b.box((0.0, FLOOR2_Y, (BAR_N + BAR_S) / 2), (WX + 0.30, 0.24, BAR_S - BAR_N + 0.30), m["limestone_light"])
    b.box((0.0, ROOF_Y + 0.05, (BAR_N + BAR_S) / 2), (WX + 0.54, 0.36, BAR_S - BAR_N + 0.54), m["trim"])
    for zf in (BAR_N + T / 2, BAR_S - T / 2):
        b.box((0.0, PARAPET_Y + 0.08, zf), (WX + 0.28, 0.18, T + 0.20), m["limestone_light"])
    for xf in (W + T / 2, E - T / 2):
        b.box((xf, PARAPET_Y + 0.08, (BAR_N + BAR_S) / 2), (T + 0.20, 0.18, BAR_S - BAR_N + 0.28), m["limestone_light"])
    b.box((0.0, ROOF_Y + 0.22, (BAR_N + BAR_S) / 2), (WX - 2 * T, 0.20, BAR_S - BAR_N - 2 * T), m["roof"], solid=True)
    # 2nd floor ceiling/floor slab (y = 4.54 .. 4.78)
    b.box((0.0, FLOOR2_Y - 0.14, (BAR_N + BAR_S) / 2), (WX - 2 * T, 0.28, BAR_S - BAR_N - 2 * T), m["plaster"], solid=True)

    # --- Central Painted-`trim` Schoolhouse Bell Cupola (y = 8.8 .. 13.6 m) ---
    b.box((0.0, 9.65, 8.50), (3.80, 1.70, 3.80), m["brick"], solid=True)
    b.box((0.0, 10.60, 8.50), (4.20, 0.24, 4.20), m["limestone_light"])
    for sx in (-1.35, 1.35):
        for sz in (-1.35, 1.35):
            b.box((sx, 11.70, 8.50 + sz), (0.34, 1.96, 0.34), m["trim"])
    b.box((0.0, 12.78, 8.50), (3.40, 0.28, 3.40), m["trim"])
    b.seen.lathe((0.0, -8.50), [(11.15, 0.45), (11.55, 0.28), (11.95, 0.10)], 10, m["brass"])
    b.seen.prism((0.0, -8.50, 12.92, 3.40, 3.40), (0.0, -8.50, 14.30, 0.18, 0.18), m["slate"])

    # --- Rear Gymnasium / Assembly Hall Wing (x = -13..+13, z = -17.30 .. +0.50; steps to -18.50!) ---
    GYM_N = N + 1.20               # -17.30 (plus 1.20 m rear yard stairs = exact -18.50!)
    # Rear North Schoolyard Wall (z = -17.30): OPEN 2.40 x 2.50 m walk-in yard door + tall gym windows!
    b.wall("x", GYM_N + T / 2, GYM_W, GYM_E, GYM_PARAPET_Y, m["brick"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.50)] + [(x, 3.20, 3.40, 6.20) for x in (-8.2, -3.8, 3.8, 8.2)],
           thick=T, bottom=FLOOR_Y)
    for ux in (-8.2, -3.8, 3.8, 8.2):
        _class_bank_ns(b, m, ux, GYM_N, -1, 3.40, 6.20, w=3.20, solid_glass=False)
    # Rear yard entrance lintel, swung-in painted `door` leaves & 4 walkable concrete yard steps!
    b.box((0.0, FLOOR_Y + 2.66, GYM_N - 0.08), (2.86, 0.28, 0.24), m["limestone_light"])
    for ds in (-1, 1):
        b.box((ds * 1.12, FLOOR_Y + 1.22, GYM_N + T + 0.56), (0.07, 2.44, 1.06), m["door"])
    for k in range(4):
        st = FLOOR_Y - k * 0.18
        b.box((0.0, st / 2, GYM_N - k * 0.30 - 0.15), (3.40, st, 0.30), m["concrete"], solid=True)
    # East & West Gym Wing Side Walls with high clerestory gym windows
    gym_zs = (-13.0, -8.4, -3.8)
    for sgn, xf in ((-1, GYM_W), (1, GYM_E)):
        b.wall("z", xf - sgn * (T / 2), GYM_N, BAR_N, GYM_PARAPET_Y, m["brick"],
               gaps=[(z, 3.20, 3.40, 6.20) for z in gym_zs], thick=T, bottom=FLOOR_Y)
        for uz in gym_zs:
            _class_bank_ew(b, m, uz, xf, sgn, 3.40, 6.20, solid_glass=False)
    # Gym wing `trim` cornice, perimeter coping & flat roof
    b.box((0.0, GYM_ROOF_Y + 0.05, (GYM_N + BAR_N) / 2), (GYM_E - GYM_W + 0.44, 0.30, BAR_N - GYM_N + 0.44), m["trim"])
    b.box((0.0, GYM_PARAPET_Y + 0.08, GYM_N + T / 2), (GYM_E - GYM_W + 0.24, 0.16, T + 0.20), m["limestone_light"])
    for xf in (GYM_W + T / 2, GYM_E - T / 2):
        b.box((xf, GYM_PARAPET_Y + 0.08, (GYM_N + BAR_N) / 2), (T + 0.20, 0.16, BAR_N - GYM_N + 0.24), m["limestone_light"])
    b.box((0.0, GYM_ROOF_Y + 0.20, (GYM_N + BAR_N) / 2), (GYM_E - GYM_W - 2 * T, 0.20, BAR_N - GYM_N - 2 * T), m["roof"], solid=True)
    # Brick boiler chimney stack rising cleanly beside the NW side of the gym wing (grounded below grade)
    b.box((GYM_W - 0.90, (FLOOR_Y - 0.45) / 2, -12.50), (1.82, FLOOR_Y + 0.45, 1.82), m["limestone"], solid=True)
    b.box((GYM_W - 0.90, (FLOOR_Y + 13.00) / 2, -12.50), (1.70, 13.00 - FLOOR_Y, 1.70), m["brick_dark"], solid=True)
    b.box((GYM_W - 0.90, 13.10, -12.50), (1.98, 0.24, 1.98), m["limestone_light"])

    # --- Walkable Ground-Floor Interior: Central Corridor, Lockers, Classroom Doors & Gym Archway ---
    # Wall separating front classroom bar from rear gym hall at z = +0.50 with HUGE 4.00 m open archway!
    b.wall("x", BAR_N + T / 2, GYM_W, GYM_E, FLOOR2_Y - 0.28, m["plaster"],
           gaps=[(0.0, 4.00, FLOOR_Y, FLOOR_Y + 2.90)], thick=0.30, bottom=FLOOR_Y)
    # Corridor walls running E-W (z = +6.40 and z = +10.60, leaving a bright 4.0 m central hallway!)
    for cz in (6.40, 10.60):
        b.wall("x", cz, W + T, -3.20, FLOOR2_Y - 0.28, m["plaster"],
               gaps=[(-21.0, 1.10, FLOOR_Y, FLOOR_Y + 2.20), (-11.0, 1.10, FLOOR_Y, FLOOR_Y + 2.20)],
               thick=0.22, bottom=FLOOR_Y)
        b.wall("x", cz, 3.20, E - T, FLOOR2_Y - 0.28, m["plaster"],
               gaps=[(11.0, 1.10, FLOOR_Y, FLOOR_Y + 2.20), (21.0, 1.10, FLOOR_Y, FLOOR_Y + 2.20)],
               thick=0.22, bottom=FLOOR_Y)
        # Closed painted classroom `door` leaves & rows of green steel hallway lockers
        for dx in (-21.0, -11.0, 11.0, 21.0):
            b.box((dx, FLOOR_Y + 1.10, cz), (1.06, 2.20, 0.08), m["door"], solid=True)
        for lx in (-16.0, -6.5, 6.5, 16.0):
            lo_z = cz + (0.28 if cz < 8.5 else -0.28)
            b.box((lx, FLOOR_Y + 0.92, lo_z), (4.60, 1.84, 0.38), m["locker"], solid=True)

    notes = (
        "Midwest kit two-storey brick neighbourhood elementary school (54.00 x 37.00 m T-plan footprint; "
        "classroom parapet 9.55 m, bell cupola 14.30 m). Front two-storey classroom bar with rusticated "
        "limestone plinth, wide triple classroom window banks, projecting Indiana-limestone street portal "
        "with blank school-name tablet (`sign_panel`), 4 walkable stone steps, and open 2.80 x 2.70 m "
        "street doorway. Rear maple-floored gymnasium/assembly hall wing with boiler chimney and open "
        "2.40 x 2.50 m rear yard doorway down 4 steps to the schoolyard, linked straight through by a "
        "walkable locker-lined central corridor. Game-painted roles: `trim`, `door`. Front faces +Z; "
        "zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_school_small", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_school_small", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
