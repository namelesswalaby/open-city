"""Midwest Kit: two-storey brick municipal fire house (30.00 x 22.00 m), two wide open engine
bays with stowed overhead doors, tall brick hose-drying tower, and walkable apparatus floor.

Run with:  python3 art/build.py kit_fire_house
Writes mods/base/models/kit_fire_house.glb and art/data/kit_fire_house.json.

A classic 1910s/1920s Midwest brick fire station:
  * Footprint: 30.00 m wide along X (-15.00 .. +15.00) by 22.00 m deep along Z (-11.00 .. +11.00)
    with a concrete front apparatus apron.
  * Two storeys of deep red firehouse brick with Indiana-limestone plinth, belt course, window
    sills/lintels, and a stepped central parapet crest holding a BLANK carved stone station tablet
    (`sign_panel`, parapet 9.90 m, central crest 11.20 m).
  * Two wide open drive-in engine bays (+Z, each 4.40 m wide x 4.10 m tall) with stowed red
    sectional overhead doors tucked against the ceiling, steel pier guards, and red alarm globe
    beacons; plus an open walk-in watch-office crew entrance (+Z, x = +10.40, 1.40 x 2.40 m).
  * Tall square brick hose-drying tower at the NW corner (4.60 x 4.60 m, rising to 19.60 m) with
    tall vertical drying louvers, limestone quoins, and steep pyramidal slate roof.
  * Walkable concrete apparatus hall with painted engine-bay guide lines, gleaming brass fireman's
    pole, turnout-gear lockers, and an open rear yard exit door (-Z).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (engine bays face +Z).
Zero on ground at the centre of the 30.00 x 22.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8e3a2f",
    "brick_dark": "#6b2b22",
    "limestone": "#d4cdbe",
    "limestone_light": "#e4dfd2",
    "concrete": "#929088",
    "floor": "#7a7871",
    "stripe": "#d4a42c",
    "fire_red": "#a82420",
    "beacon": "#d92b24",
    "door": "#8f221d",
    "glass": "#23343e",
    "trim": "#ede7d8",
    "sign_panel": "#ece6d8",
    "roof": "#3f4347",
    "slate": "#384048",
    "plaster": "#ebe6da",
    "steel": "#3a4045",
    "brass": "#d6ab45",
    "locker": "#4c5459",
    "dark": "#1b1d1f",
}

WX, WZ = 30.00, 22.00
W, E = -WX / 2, WX / 2             # -15.00 .. +15.00
N, S = -WZ / 2, WZ / 2             # -11.00 .. +11.00
T = 0.42

FLOOR_Y = 0.08
FLOOR2_Y = 5.00                    # Tall 4.9 m apparatus bay storey!
ROOF_Y = 8.90
PARAPET_Y = 9.90


def _fh_win(b, m, along, face_pos, sgn, mid, w, y0, y1, solid_glass=False):
    yc, h = (y0 + y1) / 2, y1 - y0
    if along == "x":
        b.box((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.06), m["glass"])
        if solid_glass:
            b.hit((mid, yc, face_pos - sgn * (T / 2)), (w, h, 0.14))
        b.box((mid, y0 - 0.07, face_pos + sgn * 0.06), (w + 0.24, 0.14, 0.16), m["limestone_light"])
        b.box((mid, y1 + 0.10, face_pos + sgn * 0.05), (w + 0.28, 0.20, 0.15), m["limestone_light"])
        b.box((mid, yc, face_pos - sgn * 0.06), (w, 0.06, 0.05), m["trim"])
        b.box((mid, yc, face_pos - sgn * 0.06), (0.06, h, 0.05), m["trim"])
    else:
        b.box((face_pos - sgn * (T / 2), yc, mid), (0.06, h, w), m["glass"])
        if solid_glass:
            b.hit((face_pos - sgn * (T / 2), yc, mid), (0.14, h, w))
        b.box((face_pos + sgn * 0.06, y0 - 0.07, mid), (0.16, 0.14, w + 0.24), m["limestone_light"])
        b.box((face_pos + sgn * 0.05, y1 + 0.10, mid), (0.15, 0.20, w + 0.28), m["limestone_light"])
        b.box((face_pos - sgn * 0.06, yc, mid), (0.05, 0.06, w), m["trim"])
        b.box((face_pos - sgn * 0.06, yc, mid), (0.05, h, 0.06), m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "beacon")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_fire_house")
    b.first = m["brick"]

    # --- Concrete Foundation Slab (-0.45 .. +0.08 m), Sloped Front Bay Apron & Apparatus Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, 0.0), (WX - 2 * T, 0.028, WZ - 2 * T), m["floor"])
    # Sloped concrete driveway apron in front of the two engine bays (+Z = +11.0 .. +12.2)
    b.slab([(-11.0, S + 1.20), (5.60, S + 1.20), (5.60, S), (-11.0, S)],
           -0.12, -0.12, m["concrete"], solid=True,
           top_y=[0.01, 0.01, FLOOR_Y, FLOOR_Y], bottom_y=[-0.12, -0.12, -0.12, -0.12])
    # Painted yellow apparatus-bay parking guide stripes on the concrete floor!
    for bx in (-6.80, 1.40):
        for sx in (-1.85, 1.85):
            b.box((bx + sx, FLOOR_Y + 0.028, 0.20), (0.14, 0.012, 16.40), m["stripe"])

    # --- Front South Facade (+Z = +11.00): TWO Wide Open Engine Bays (-6.80 & +1.40) + Crew Entry (+10.40) ---
    BAY1_X, BAY2_X = -6.80, 1.40
    CREW_X = 10.40
    b.wall("x", S - T / 2, W, E, FLOOR2_Y, m["brick"],
           gaps=[(BAY1_X, 4.40, FLOOR_Y, FLOOR_Y + 4.10),
                 (BAY2_X, 4.40, FLOOR_Y, FLOOR_Y + 4.10),
                 (CREW_X, 1.40, FLOOR_Y, FLOOR_Y + 2.40),
                 (7.40, 1.50, 1.35, 3.20), (13.10, 1.50, 1.35, 3.20)],
           thick=T, bottom=FLOOR_Y)
    for ux in (7.40, 13.10):
        _fh_win(b, m, "x", S, 1, ux, 1.50, 1.35, 3.20, solid_glass=True)
    # Engine bay heavy limestone lintels, steel jamb bumpers, red alarm beacons & stowed overhead doors!
    for bx in (BAY1_X, BAY2_X):
        b.box((bx, FLOOR_Y + 4.28, S + 0.08), (4.96, 0.36, 0.24), m["limestone_light"])
        for ds in (-2.28, 2.28):
            b.box((bx + ds, 0.65, S + 0.08), (0.20, 1.15, 0.22), m["stripe"])
        # Twin glowing red fire-station warning globe lamps beside each bay!
        b.box((bx - 2.65, 3.55, S + 0.14), (0.22, 0.28, 0.22), m["beacon"])
        b.box((bx + 2.65, 3.55, S + 0.14), (0.22, 0.28, 0.22), m["beacon"])
        # Stowed horizontal red-and-glass sectional overhead bay door tucked cleanly near ceiling (y = 4.38)
        b.box((bx, 4.38, S - 2.60), (4.20, 0.10, 3.80), m["fire_red"])
        b.box((bx, 4.34, S - 1.40), (3.40, 0.06, 0.72), m["glass"])
    # Open crew watch-office doorway limestone surround & swung-in red `door` leaf
    b.box((CREW_X, FLOOR_Y + 2.52, S + 0.06), (1.76, 0.24, 0.18), m["limestone_light"])
    b.box((CREW_X + 0.64, FLOOR_Y + 1.18, S - T - 0.62), (0.06, 2.34, 1.18), m["door"])

    # Floor 2 South Facade (bunkroom & dayroom windows + stepped central parapet & BLANK stone tablet!)
    f2_s_xs = (-11.6, -6.8, -2.7, 1.4, 7.4, 10.4, 13.1)
    b.wall("x", S - T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(x, 1.50, 5.85, 7.95) for x in f2_s_xs], thick=T, bottom=FLOOR2_Y)
    for ux in f2_s_xs:
        _fh_win(b, m, "x", S, 1, ux, 1.50, 5.85, 7.95)
    # Stepped Central Firehouse Parapet Crest over the two engine bays (x = -9.5 .. +4.1, y = 9.9 .. 11.2 m)
    b.box((-2.70, PARAPET_Y + 0.62, S - 0.21), (13.60, 1.24, 0.44), m["brick"], solid=True)
    b.box((-2.70, PARAPET_Y + 1.32, S - 0.18), (14.10, 0.18, 0.56), m["limestone_light"])
    b.box((-2.70, PARAPET_Y + 0.58, S + 0.06), (8.60, 0.74, 0.12), m["sign_panel"])   # BLANK station plaque!

    # --- Side Walls (-X = -15.00 & +X = +15.00) & Rear Alley Wall (-Z = -11.00) ---
    side_zs = (-6.2, -1.8, 2.6, 6.8)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, S, FLOOR2_Y, m["brick"],
               gaps=[(z, 1.50, 1.45, 3.45) for z in side_zs], thick=T, bottom=FLOOR_Y)
        b.wall("z", xf - sgn * (T / 2), N, S, PARAPET_Y, m["brick"],
               gaps=[(z, 1.50, 5.85, 7.95) for z in side_zs], thick=T, bottom=FLOOR2_Y)
        for uz in side_zs:
            _fh_win(b, m, "z", xf, sgn, uz, 1.50, 1.45, 3.45, solid_glass=True)
            _fh_win(b, m, "z", xf, sgn, uz, 1.50, 5.85, 7.95)

    # Rear Alley Wall (-Z = -11.00): open walk-in rear yard doorway (+10.40) + rear apparatus/bunkroom windows
    n_xs = (-6.8, -1.5, 3.8)
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick"],
           gaps=[(10.40, 1.60, FLOOR_Y, FLOOR_Y + 2.35)] + [(x, 1.60, 1.55, 3.55) for x in n_xs],
           thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(x, 1.50, 5.85, 7.95) for x in (-6.8, -1.5, 3.8, 10.4)], thick=T, bottom=FLOOR2_Y)
    for ux in n_xs:
        _fh_win(b, m, "x", N, -1, ux, 1.60, 1.55, 3.55, solid_glass=True)
    for ux in (-6.8, -1.5, 3.8, 10.4):
        _fh_win(b, m, "x", N, -1, ux, 1.50, 5.85, 7.95)
    b.box((10.40, FLOOR_Y + 2.48, N - 0.06), (1.92, 0.22, 0.16), m["limestone_light"])
    b.box((10.40 + 0.72, FLOOR_Y + 1.16, N + T + 0.66), (0.06, 2.30, 1.30), m["door"])

    # Wrapping Limestone Belt Courses, Perimeter Parapet Coping & Flat Dark Roof (tucked inside parapets!)
    b.box((0.0, FLOOR2_Y, 0.0), (WX + 0.30, 0.26, WZ + 0.30), m["limestone_light"])
    b.box((0.0, ROOF_Y + 0.06, 0.0), (WX + 0.50, 0.30, WZ + 0.50), m["limestone_light"])
    for zf in (N + T / 2, S - T / 2):
        b.box((0.0, PARAPET_Y + 0.08, zf), (WX + 0.26, 0.16, T + 0.18), m["limestone_light"])
    for xf in (W + T / 2, E - T / 2):
        b.box((xf, PARAPET_Y + 0.08, 0.0), (T + 0.18, 0.16, WZ + 0.26), m["limestone_light"])
    b.box((0.0, ROOF_Y + 0.26, 0.0), (WX - 2 * T, 0.22, WZ - 2 * T), m["roof"], solid=True)

    # --- Signature Tall Brick Hose-Drying Tower at NW Corner (x = -15.0 .. -10.4, z = -11.0 .. -6.4, h = 19.6 m!) ---
    HT_X, HT_Z = W + 2.30, N + 2.30     # (-12.70, -8.70)
    b.box((HT_X, (ROOF_Y + 17.60) / 2, HT_Z), (4.60, 17.60 - ROOF_Y, 4.60), m["brick"], solid=True)
    for sx in (-2.15, 2.15):
        for sz in (-2.15, 2.15):
            b.box((HT_X + sx, (ROOF_Y + 17.60) / 2, HT_Z + sz), (0.50, 17.60 - ROOF_Y, 0.50), m["limestone"])
    # Vertical louvered hose-drying air slits on all four faces of the hose tower
    for sgn in (-1, 1):
        b.box((HT_X, 13.80, HT_Z + sgn * 2.32), (1.10, 4.60, 0.12), m["steel"])
        b.box((HT_X + sgn * 2.32, 13.80, HT_Z), (0.12, 4.60, 1.10), m["steel"])
    b.box((HT_X, 17.55, HT_Z), (5.16, 0.36, 5.16), m["limestone_light"])
    b.seen.prism((HT_X, -HT_Z, 17.73, 5.10, 5.10), (HT_X, -HT_Z, 19.35, 0.20, 0.20), m["slate"])
    b.solid.prism((HT_X, -HT_Z, 17.73, 5.10, 5.10), (HT_X, -HT_Z, 19.35, 0.20, 0.20), b.first)
    b.seen.lathe((HT_X, -HT_Z), [(19.25, 0.16), (19.65, 0.0)], 6, m["brass"])

    # --- Walkable Apparatus Floor Interior: Ceiling Slab, Brass Fireman's Pole, Gear Lockers & Watch Partition ---
    b.box((0.0, FLOOR2_Y - 0.18, 0.0), (WX - 2 * T, 0.36, WZ - 2 * T), m["plaster"], solid=True)
    # Gleaming Brass Fireman's Pole dropping from bunkroom ceiling to rubber mat (x = +6.00, z = +1.00)
    b.seen.lathe((6.00, -1.00), [(FLOOR_Y, 0.06), (FLOOR2_Y - 0.20, 0.06)], 10, m["brass"])
    b.seen.lathe((6.00, -1.00), [(FLOOR_Y, 0.65), (FLOOR_Y + 0.06, 0.65)], 12, m["dark"])
    # Firefighter turnout-gear locker wall along interior west wall (clear of Bay 1!)
    b.box((W + T + 0.42, FLOOR_Y + 1.02, 0.0), (0.66, 2.04, 13.20), m["locker"], solid=True)
    # Partition separating apparatus room from east watch office / stairwell with wide open passage!
    b.wall("z", 5.20, N + T, S - T, FLOOR2_Y - 0.36, m["plaster"],
           gaps=[(2.50, 2.40, FLOOR_Y, FLOOR_Y + 2.60), (-5.50, 2.40, FLOOR_Y, FLOOR_Y + 2.60)],
           thick=0.24, bottom=FLOOR_Y)

    notes = (
        "Midwest kit two-storey brick municipal fire house (30.00 x 22.00 m footprint; parapet 9.90 m, "
        "stepped crest 11.20 m, NW hose-drying tower 19.65 m). Deep red firehouse brick with Indiana "
        "limestone trim, blank carved stone station plaque (`sign_panel`), two wide open drive-in "
        "engine bays (4.40 x 4.10 m each) with stowed red sectional overhead doors, red alarm globe "
        "beacons, open watch-office crew entry (+Z) and rear yard exit (-Z), walkable concrete "
        "apparatus hall with bay stripes, gleaming brass fireman's pole, and turnout-gear lockers. "
        "Engine bays face +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_fire_house", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_fire_house", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
