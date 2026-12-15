"""Midwest Kit: two-storey flat-fronted Italianate brick Victorian house (12.00 x 17.00 m),
tall narrow windows, deep bracketed cornice, small front porch, belvedere cupola; `roof`, `trim`, `door` painted.

Run with:  python3 art/build.py kit_victorian_brick
Writes mods/base/models/kit_victorian_brick.glb and art/data/kit_victorian_brick.json.

The Victorian quarter's stately brick Italianate companion to `kit_victorian_frame`:
  * Footprint: ~12.0 x 17.0 m (10.60 x 13.40 m flat-fronted brick body plus 0.62 m overhanging
    bracketed cornice, small projecting front Italianate porch with 4 stone steps, and rear stoop).
  * Pressed red-brown Victorian brick (fixed colour!) on a raised rusticated Indiana-limestone
    foundation (0.80 m above grade), with tall narrow double-hung Italianate windows crowned by
    keystoned limestone hood moulds and sills.
  * Deep bracketed Italianate cornice (`trim`) wrapping all four eaves under a low-pitched hipped
    `roof`, twin brick chimneys, and a classic central glazed Italianate belvedere cupola (12.25 m).
  * Small centered front entry porch with paired chamfered `trim` posts, open walk-in front doorway
    (1.30 x 2.50 m, swung-in double `door` leaves), open rear kitchen doorway (1.05 x 2.20 m), and
    walkable central-hall parlor interior.
  * Game-painted roles: `roof`, `trim`, `door` (brick, limestone, glass, porch deck keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front faces +Z). Zero on ground.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Game-painted roles ONLY (`roof`, `trim`, `door`)
    "roof": "#3a3f45",
    "trim": "#eae2d0",
    "door": "#42211c",
    # Fixed masonry / glazing / interior roles
    "brick": "#8b3f31",
    "brick_dark": "#692e24",
    "limestone": "#c4bdb0",
    "limestone_light": "#dcd6c8",
    "glass": "#22333d",
    "porch_deck": "#7c7468",
    "floor": "#825f3f",
    "plaster": "#ede8dc",
    "timber": "#5e3e25",
    "concrete": "#929088",
    "dark": "#1b1d1f",
}

BW, BE = -5.30, 5.30               # 10.60 m brick width (+ 0.62 m eaves each side = 11.84 m!)
BN, BS = -6.70, 6.70               # 13.40 m brick depth (+ front porch/steps & rear stoop = ~17.0 m!)
T = 0.30

FLOOR_Y = 0.80                     # 4 risers x 0.20 m
FLOOR2_Y = 4.40
EAVE_Y = 8.10
RIDGE_Y = 10.35


def _ital_win(b, m, along, face_pos, sgn, mid, y0, y1, w=0.96, solid_glass=True):
    """Tall narrow Italianate window with limestone sill, keystoned stone hood, and `trim` sash."""
    yc, h = (y0 + y1) / 2, y1 - y0
    if along == "x":
        b.box((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.05), m["glass"])
        if solid_glass:
            b.hit((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.12))
        b.box((mid, y0 - 0.07, face_pos + sgn * 0.06), (w + 0.24, 0.14, 0.16), m["limestone_light"])
        # Curved-feel stepped Italianate limestone hood mould & keystone
        b.box((mid, y1 + 0.10, face_pos + sgn * 0.06), (w + 0.30, 0.18, 0.16), m["limestone_light"])
        b.box((mid, y1 + 0.22, face_pos + sgn * 0.06), (w * 0.66, 0.12, 0.16), m["limestone_light"])
        b.box((mid, y1 + 0.16, face_pos + sgn * 0.09), (0.22, 0.30, 0.18), m["limestone_light"])
        # Painted `trim` inner sash frame
        b.box((mid, yc, face_pos - sgn * 0.05), (w, 0.06, 0.05), m["trim"])
        b.box((mid, yc, face_pos - sgn * 0.05), (0.06, h, 0.05), m["trim"])
    else:
        b.box((face_pos - sgn * (T / 2), yc, mid), (0.05, h, w), m["glass"])
        if solid_glass:
            b.hit((face_pos - sgn * (T / 2), yc, mid), (0.12, h, w))
        b.box((face_pos + sgn * 0.06, y0 - 0.07, mid), (0.16, 0.14, w + 0.24), m["limestone_light"])
        b.box((face_pos + sgn * 0.06, y1 + 0.10, mid), (0.16, 0.18, w + 0.30), m["limestone_light"])
        b.box((face_pos + sgn * 0.06, y1 + 0.22, mid), (0.16, 0.12, w * 0.66), m["limestone_light"])
        b.box((face_pos + sgn * 0.09, y1 + 0.16, mid), (0.18, 0.30, 0.22), m["limestone_light"])
        b.box((face_pos - sgn * 0.05, yc, mid), (0.05, 0.06, w), m["trim"])
        b.box((face_pos - sgn * 0.05, yc, mid), (0.05, h, 0.06), m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role == "glass" else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_victorian_brick")
    b.first = m["brick"]

    # --- Rusticated Indiana-Limestone Raised Basement (-0.45 .. +0.80 m) & Hardwood Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (BE - BW + 0.14, FLOOR_Y + 0.45, BS - BN + 0.14), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y - 0.04, 0.0), (BE - BW + 0.24, 0.12, BS - BN + 0.24), m["limestone_light"])
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (BE - BW - 2 * T, 0.03, BS - BN - 2 * T), m["floor"])

    # --- Flat-Fronted South Facade (+Z = +6.70): Tall Paired Italianate Windows & Open Entry ---
    # Paired narrow Italianate parlor windows flanking the centered entrance (3 formal bays!)
    f1_xs = (-3.65, -2.45, 2.45, 3.65)
    f2_xs = (-3.65, -2.45, 0.0, 2.45, 3.65)
    b.wall("x", BS - T / 2, BW, BE, FLOOR2_Y, m["brick"],
           gaps=[(0.0, 1.36, FLOOR_Y, FLOOR_Y + 2.46), (0.0, 1.36, FLOOR_Y + 2.66, FLOOR_Y + 3.24)] +
                [(x, 0.90, 1.40, 3.80) for x in f1_xs],
           thick=T, bottom=FLOOR_Y)
    b.wall("x", BS - T / 2, BW, BE, EAVE_Y, m["brick"],
           gaps=[(x, 0.90, 5.05, 7.25) for x in f2_xs], thick=T, bottom=FLOOR2_Y)
    for ux in f1_xs:
        _ital_win(b, m, "x", BS, 1, ux, 1.40, 3.80, w=0.90)
    for ux in f2_xs:
        _ital_win(b, m, "x", BS, 1, ux, 5.05, 7.25, w=0.90, solid_glass=False)
    # Front doorway transom, `trim` surround & swung-in double painted `door` leaves!
    b.box((0.0, FLOOR_Y + 2.56, BS - 0.05), (1.46, 0.16, 0.20), m["trim"], solid=True)
    b.box((0.0, FLOOR_Y + 2.95, BS - T / 2), (1.36, 0.58, 0.05), m["glass"])
    b.box((0.0, FLOOR_Y + 3.36, BS + 0.06), (1.72, 0.20, 0.16), m["limestone_light"])
    for ds in (-1, 1):
        b.box((ds * 0.62, FLOOR_Y + 1.21, BS - T - 0.34), (0.06, 2.42, 0.62), m["door"])

    # --- East (+5.30) & West (-5.30) Brick Side Facades: Rhythmic Tall Narrow Windows ---
    side_zs = (-4.40, -1.50, 1.50, 4.40)
    for sgn, xf in ((-1, BW), (1, BE)):
        b.wall("z", xf - sgn * (T / 2), BN, BS, FLOOR2_Y, m["brick"],
               gaps=[(z, 0.94, 1.40, 3.75) for z in side_zs], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2), BN, BS, EAVE_Y, m["brick"],
               gaps=[(z, 0.94, 5.05, 7.25) for z in side_zs], thick=T, bottom=FLOOR2_Y)
        for uz in side_zs:
            _ital_win(b, m, "z", xf, sgn, uz, 1.40, 3.75, w=0.94)
            _ital_win(b, m, "z", xf, sgn, uz, 5.05, 7.25, w=0.94, solid_glass=False)

    # --- North Rear Facade (-Z = -6.70): Open Back Kitchen Door + Tall Rear Windows ---
    b.wall("x", BN + T / 2, BW, BE, FLOOR2_Y, m["brick"],
           gaps=[(0.0, 1.12, FLOOR_Y, FLOOR_Y + 2.25), (-3.10, 0.96, 1.55, 3.65), (3.10, 0.96, 1.55, 3.65)],
           thick=T, bottom=FLOOR_Y)
    b.wall("x", BN + T / 2, BW, BE, EAVE_Y, m["brick"],
           gaps=[(x, 0.96, 5.05, 7.20) for x in (-3.10, 0.0, 3.10)], thick=T, bottom=FLOOR2_Y)
    for ux in (-3.10, 3.10):
        _ital_win(b, m, "x", BN, -1, ux, 1.55, 3.65, w=0.96)
    for ux in (-3.10, 0.0, 3.10):
        _ital_win(b, m, "x", BN, -1, ux, 5.05, 7.20, w=0.96, solid_glass=False)
    b.box((0.0, FLOOR_Y + 2.36, BN - 0.06), (1.40, 0.18, 0.16), m["limestone_light"])
    b.box((0.50, FLOOR_Y + 1.11, BN + T + 0.52), (0.06, 2.20, 1.00), m["door"])

    # Corner limestone quoins accenting all four brick corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            for qy in [1.10 + k * 0.65 for k in range(10)]:
                b.box((sx * (BE - 0.14), qy, sz * (BS - 0.14)), (0.36, 0.34, 0.36), m["limestone_light"])

    # --- Small Centered Italianate Front Porch (+Z = +6.70 .. +8.10 + 4 stone steps to +9.10? Wait: keep <= 17.0 m!) ---
    # Porch deck z = +6.70 .. +7.90 (1.20 m deep) + 4 steps x 0.24 m = +8.86 (total depth with rear stoop = 16.96 m!)
    P_S = 7.90
    b.box((0.0, (FLOOR_Y - 0.45) / 2, (BS + P_S) / 2), (3.60, FLOOR_Y + 0.45, P_S - BS), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, (BS + P_S) / 2), (3.72, 0.08, P_S - BS + 0.10), m["porch_deck"], solid=True)
    for k in range(4):
        st = FLOOR_Y - k * 0.20
        b.box((0.0, st / 2, P_S + k * 0.24 + 0.12), (2.20, st, 0.24), m["limestone_light"], solid=True)
    for sx in (-1.26, 1.26):
        b.box((sx, 0.46, P_S + 0.48), (0.30, 0.92, 0.96), m["limestone"], solid=True)
        b.box((sx, 0.96, P_S + 0.48), (0.36, 0.10, 1.04), m["limestone_light"])
    # Paired chamfered square Italianate porch columns (`trim`) + bracketed flat porch canopy
    for px in (-1.62, -1.26, 1.26, 1.62):
        b.box((px, FLOOR_Y + 1.72, P_S - 0.16), (0.18, 3.44, 0.18), m["trim"], solid=True)
        b.box((px, FLOOR_Y + 0.20, P_S - 0.16), (0.26, 0.40, 0.26), m["trim"])
    b.box((0.0, 4.32, (BS + P_S) / 2 + 0.08), (4.00, 0.34, P_S - BS + 0.36), m["trim"], solid=True)
    b.box((0.0, 4.54, (BS + P_S) / 2 + 0.06), (3.80, 0.14, P_S - BS + 0.22), m["roof"])
    # Small decorative console brackets under the front porch canopy
    for bx in (-1.65, -0.85, 0.0, 0.85, 1.65):
        b.box((bx, 4.06, P_S - 0.05), (0.12, 0.24, 0.24), m["trim"])

    # --- Small Rear Kitchen Stoop & Bracketed Hood (-Z = -6.70 .. -8.10) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, BN - 0.55), (2.20, FLOOR_Y + 0.45, 1.10), m["concrete"], solid=True)
    for k in range(4):
        st = FLOOR_Y - k * 0.20
        b.box((0.0, st / 2, BN - 1.10 - k * 0.22 - 0.11), (1.50, st, 0.22), m["concrete"], solid=True)
    b.box((0.0, 3.45, BN - 0.58), (2.30, 0.14, 1.16), m["roof"])
    for bx in (-0.95, 0.95):
        b.beam((bx, 2.75, BN), (bx, 3.40, BN - 1.00), 0.10, 0.12, m["trim"])

    # --- Signature Deep Bracketed Italianate Cornice (`trim` role!) ---
    CO = 0.62
    # Deep projecting cornice crown & frieze board wrapping all 4 walls
    b.box((0.0, EAVE_Y - 0.34, 0.0), (BE - BW + 0.22, 0.38, BS - BN + 0.22), m["trim"])
    b.box((0.0, EAVE_Y + 0.02, 0.0), (BE - BW + 2 * CO, 0.32, BS - BN + 2 * CO), m["trim"], solid=True)
    # Paired decorative Italianate console brackets ringing all four facades!
    for bx in [-4.80 + k * 1.20 for k in range(9)]:
        for sgn, zf in ((-1, BN), (1, BS)):
            b.box((bx - 0.14, EAVE_Y - 0.32, zf + sgn * 0.26), (0.11, 0.44, 0.42), m["trim"])
            b.box((bx + 0.14, EAVE_Y - 0.32, zf + sgn * 0.26), (0.11, 0.44, 0.42), m["trim"])
    for bz in [-6.00 + k * 1.20 for k in range(11)]:
        for sgn, xf in ((-1, BW), (1, BE)):
            b.box((xf + sgn * 0.26, EAVE_Y - 0.32, bz - 0.14), (0.42, 0.44, 0.11), m["trim"])
            b.box((xf + sgn * 0.26, EAVE_Y - 0.32, bz + 0.14), (0.42, 0.44, 0.11), m["trim"])

    # --- Low-Pitched Italianate Hipped `roof`, Belvedere Cupola & Twin Brick Chimneys ---
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.14, BE - BW + 2 * CO, BS - BN + 2 * CO),
                 (0.0, 0.0, RIDGE_Y, 3.60, 4.40), m["roof"])
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.14, BE - BW + 2 * CO, BS - BN + 2 * CO),
                  (0.0, 0.0, RIDGE_Y, 3.60, 4.40), b.first)
    # Central glazed Italianate Belvedere Cupola (y = 10.20 .. 12.40 m)
    b.box((0.0, 10.95, 0.40), (3.10, 1.50, 3.10), m["trim"], solid=True)
    for sgn in (-1, 1):
        for du in (-0.65, 0.65):
            b.box((du, 11.02, 0.40 + sgn * 1.56), (0.62, 0.92, 0.06), m["glass"])
            b.box((sgn * 1.56, 11.02, 0.40 + du), (0.06, 0.92, 0.62), m["glass"])
    b.box((0.0, 11.74, 0.40), (3.64, 0.18, 3.64), m["trim"])
    b.seen.prism((0.0, -0.40, 11.82, 3.64, 3.64), (0.0, -0.40, 12.60, 0.20, 0.20), m["roof"])
    # Twin symmetrical corbelled brick chimneys rising from east and west roof slopes
    for cx in (-3.60, 3.60):
        b.box((cx, 9.75, -1.60), (0.92, 3.80, 0.92), m["brick_dark"], solid=True)
        b.box((cx, 11.55, -1.60), (1.10, 0.22, 1.10), m["brick"])
        b.box((cx, 11.70, -1.60), (1.02, 0.10, 1.02), m["limestone_light"])

    # --- Walkable Central-Hall Victorian Parlor Interior ---
    b.box((0.0, FLOOR2_Y - 0.14, 0.0), (BE - BW - 2 * T, 0.28, BS - BN - 2 * T), m["plaster"], solid=True)
    # Flanking central hallway walls with wide open parlor & dining archways
    for hx in (-1.70, 1.70):
        b.wall("z", hx, BN + T, BS - T, FLOOR2_Y - 0.28, m["plaster"],
               gaps=[(3.00, 2.20, FLOOR_Y, FLOOR_Y + 2.50), (-2.80, 2.00, FLOOR_Y, FLOOR_Y + 2.40)],
               thick=0.18, bottom=FLOOR_Y)
    # Fixed-colour brick & timber parlor fireplace against the west wall
    b.box((BW + T + 0.28, FLOOR_Y + 1.05, 0.0), (0.56, 2.10, 1.90), m["brick_dark"], solid=True)
    b.box((BW + T + 0.36, FLOOR_Y + 1.56, 0.0), (0.68, 0.12, 2.15), m["timber"])
    b.box((BW + T + 0.50, FLOOR_Y + 0.60, 0.0), (0.14, 1.00, 1.00), m["dark"])

    notes = (
        "Midwest kit two-storey flat-fronted Italianate brick Victorian house (12.0 x 17.0 m footprint; "
        "eaves 8.10 m, belvedere cupola 12.60 m). Pressed red-brown brick (fixed colour) on a rusticated "
        "Indiana-limestone basement with corner quoins, tall narrow paired windows with keystoned limestone "
        "hoods, deep paired-bracket `trim` cornice, low-pitched hipped `roof` with glazed belvedere cupola "
        "and twin brick chimneys, small centered front Italianate porch with 4 stone steps, open walk-in "
        "front (1.36 x 2.46 m) and rear (1.12 x 2.25 m) doorways with swung-in `door` leaves, and walkable "
        "central-hall parlor interior. Game-painted roles: `roof`, `trim`, `door`. Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_victorian_brick", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_victorian_brick", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 5.5, 0.0)))


if __name__ == "__main__":
    build()
