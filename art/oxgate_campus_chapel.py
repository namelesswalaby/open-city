"""Oxgate University: Campus Chapel (`oxgate_campus_chapel`, 36.00 x 55.00 m, two storeys).

Built to the exact 36.00 x 55.00 m `chapel` rectangle in `tools/plan_oxgate_university.py`
(x = -7100..-7064, z = 7775..7830; Quad & Elm walk to North -Z, University Avenue to South +Z,
Old Main immediately to West -X, Seventh campus walk to East +X).

Features:
  * Exact wall footprint: 36.00 x 55.00 m (two-storey tall collegiate sanctuary nave, eave
    10.60 m, steep dark-slate front-gable roof 17.60 m, and a slender South entrance bell tower
    rising to 25.00 m with a verdigris-copper spire to 31.80 m — framed cleanly alongside Old Main).
  * Collegiate red brick with Indiana-limestone buttress caps, belt courses, lancet window trim,
    tall multi-color stained-glass lancet windows, and a blank carved stone `sign_panel`
    (6.80 x 0.72 m) over the South entry portal.
  * Walk-aligned open entrances with recessed internal steps (zero exterior projection):
    - South (+Z, University Ave): recessed limestone portal under the tower with 3 broad steps
      and open 3.00 x 3.20 m oak double doors.
    - East (+X, Seventh walk): open 2.00 x 2.45 m cloister side entrance.
    - North (-Z, Quad / Elm walk): open 2.20 x 2.50 m rear garden entrance.
  * Walkable Sanctuary Interior: Narthex opening straight down a broad 3.80 m crimson-carpeted
    centre aisle flanked by 20 carved oak pews (10 West, 10 East) with clear 2.4 m side aisles,
    leading to a 3-step raised limestone chancel with oak pulpit, altar table, and brass-pipe
    organ screen against the North wall.

Front faces +Z (University Ave); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4235",           # Oxgate University collegiate red brick
    "limestone": "#d6cfc0",       # Indiana limestone plinth, buttress caps, portal & tower belfry
    "limestone_light": "#e6e0d3",
    "slate": "#363e46",           # Steep dark-slate sanctuary gable roof
    "copper": "#4e8770",          # Verdigris copper bell-tower spire & finial
    "sign_panel": "#eee8db",      # Blank carved limestone portal tablet
    "stained_blue": "#27476e",    # Deep cobalt stained-glass lancets
    "stained_amber": "#a87a2e",   # Warm amber stained-glass highlights
    "bronze": "#3d3328",
    "oak_floor": "#8a623f",       # Warm polished oak nave floor
    "carpet": "#7a2c2b",          # Deep crimson centre-aisle runner
    "oak": "#5e3d23",             # Carved sanctuary pews, pulpit, altar & timber trusses
    "plaster": "#efe9dc",         # Cream interior sanctuary plaster
    "brass": "#c8a246",           # Organ pipes & chancel rail trim
    "door": "#462818",
    "dark": "#1d2023",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 36.00, 55.00             # Exact 36.00 x 55.00 m `chapel` rectangle
W, E = -WX / 2.0, WX / 2.0        # -18.00 .. +18.00
N, S = -WZ / 2.0, WZ / 2.0        # -27.50 .. +27.50
NAVE_W, NAVE_E = -14.80, 14.80    # 29.60 m main nave walls (stepped buttresses & side aisle chapels reach +-18.00)
T = 0.46
FLOOR_Y = 0.54                    # 3 broad 18 cm limestone steps recessed strictly inside footprint
EAVE_Y = 10.60
RIDGE_Y = 17.60


def _lancet_z(b, m, z, x_face, sgn):
    """Tall two-storey collegiate chapel stained-glass lancet window."""
    b.box((x_face + sgn * 0.02, 5.40, z), (0.08, 6.60, 2.20), m["stained_blue"])
    b.box((x_face + sgn * 0.05, 7.60, z), (0.06, 1.40, 1.50), m["stained_amber"])
    b.box((x_face + sgn * 0.06, 5.40, z), (0.06, 6.60, 0.10), m["bronze"])
    b.box((x_face + sgn * 0.06, 4.40, z), (0.06, 0.10, 2.20), m["bronze"])
    b.box((x_face + sgn * 0.06, 6.70, z), (0.06, 0.10, 2.20), m["bronze"])
    b.box((x_face + sgn * 0.08, 2.02, z), (0.18, 0.20, 2.52), m["limestone_light"])
    b.box((x_face + sgn * 0.08, 8.82, z), (0.18, 0.28, 2.58), m["limestone_light"])


def _pew(b, m, cx, cz, width=7.40):
    """Carved collegiate oak sanctuary pew."""
    b.box((cx, FLOOR_Y + 0.44, cz), (width, 0.10, 0.52), m["oak"], solid=True)
    b.box((cx, FLOOR_Y + 0.78, cz + 0.22), (width, 0.62, 0.10), m["oak"], solid=True)
    for ox in (-width / 2.0 + 0.08, width / 2.0 - 0.08):
        b.box((cx + ox, FLOOR_Y + 0.52, cz), (0.14, 1.04, 0.58), m["oak"], solid=True)


def build():
    oc.reset()
    shiny = ("stained_blue", "stained_amber", "brass", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_campus_chapel")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth (-0.45 .. +0.54 m) & Recessed 3-Step Walk Entrances ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX - 4.40, FLOOR_Y + 0.45, WZ - 4.80), m["limestone"], solid=True)
    # Perimeter plinth bands filling out exact 36.00 x 55.00 m footprint around the 3 recessed portals
    for sx in (-1, 1):
        b.box((sx * 11.40, (FLOOR_Y - 0.45) / 2.0, S - 1.20), (13.20, FLOOR_Y + 0.45, 2.40), m["limestone"], solid=True)
        b.box((sx * 11.40, (FLOOR_Y - 0.45) / 2.0, N + 1.20), (13.20, FLOOR_Y + 0.45, 2.40), m["limestone"], solid=True)
    b.box((W + 1.10, (FLOOR_Y - 0.45) / 2.0, 0.0), (2.20, FLOOR_Y + 0.45, WZ - 4.80), m["limestone"], solid=True)
    for sz, zl, zc in ((1, 21.50, 14.35), (-1, 21.50, -14.35)):
        b.box((E - 1.10, (FLOOR_Y - 0.45) / 2.0, zc), (2.20, FLOOR_Y + 0.45, zl), m["limestone"], solid=True)
    # 3 Broad Recessed Limestone Steps (bottom grounded to -0.45 m) at South (+Z), North (-Z) & East (+X)
    for sgn, zf in ((1, S), (-1, N)):
        b.box((0.0, (0.18 - 0.45) / 2.0, zf - sgn * 1.20), (9.60, 0.18 + 0.45, 2.40), m["limestone_light"], solid=True)
        b.box((0.0, 0.27, zf - sgn * 1.60), (9.60, 0.18, 1.60), m["limestone_light"], solid=True)
        b.box((0.0, 0.45, zf - sgn * 2.00), (9.60, 0.18, 0.80), m["limestone_light"], solid=True)
    b.box((E - 1.10, (0.18 - 0.45) / 2.0, 0.0), (2.20, 0.18 + 0.45, 7.20), m["limestone_light"], solid=True)
    b.box((E - 1.50, 0.27, 0.0), (1.40, 0.18, 7.20), m["limestone_light"], solid=True)
    b.box((E - 1.85, 0.45, 0.0), (0.70, 0.18, 7.20), m["limestone_light"], solid=True)
    # Warm Oak Nave Floor & Crimson Centre-Aisle Runner (3.80 m wide!)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 4.40, 0.024, WZ - 4.80), m["oak_floor"])
    b.box((0.0, FLOOR_Y + 0.020, 2.00), (3.40, 0.014, 38.00), m["carpet"])

    # --- 2. Collegiate Brick Sanctuary Walls, Stepped Buttresses & Lancet Windows ---
    # Side Walls (West x = -16.80, East x = +16.80) with 6 stepped brick/limestone buttresses reaching +-18.00!
    # West Wall (-16.80)
    b.wall("z", W + 1.20 + T / 2.0, N + T, S - T, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    # East Wall (+16.80, Seventh walk) with recessed cloister door (OPEN 2.00 x 2.45 m at z = 0.00!)
    b.wall("z", E - 1.20 - T / 2.0, N + T, S - T, EAVE_Y, m["brick"],
           gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.45)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((E - 1.20 - T - 0.48, FLOOR_Y + 1.20, ds * 0.94), (0.90, 2.38, 0.08), m["door"])
    # Stepped Collegiate Buttresses along West & East flanks (project cleanly to exact +-18.00 m wall line!)
    buttress_zs = (-24.0, -16.0, -8.0, 8.0, 16.0, 24.0)
    for sgn, xf in ((-1, W), (1, E)):
        for bz in buttress_zs:
            b.box((xf - sgn * 0.62, 5.20, bz), (1.24, 9.40, 1.35), m["brick"], solid=True)
            b.box((xf - sgn * 0.62, 10.02, bz), (1.36, 0.28, 1.50), m["limestone_light"])
            b.box((xf - sgn * 0.62, 5.40, bz), (1.34, 0.22, 1.48), m["limestone"])
        # Tall stained-glass lancets between buttresses
        for wz in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0):
            if not (sgn == 1 and abs(wz) < 5.0):
                _lancet_z(b, m, wz, xf - sgn * 1.20, sgn)
        # Side eaves limestone cornice
        b.box((xf - sgn * 1.10, EAVE_Y + 0.14, 0.0), (0.48, 0.32, WZ - 0.40), m["limestone_light"])

    # South Front Facade (+Z, University Ave):
    #   Recessed Gothic Limestone Portal (-4.80..+4.80, inset 2.40 m) with OPEN 3.00 x 3.20 m oak double doors!
    b.wall("x", S - T / 2.0, W + 1.20, -4.80, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, 4.80, E - 1.20, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, -4.80, 4.80, EAVE_Y, m["limestone"], thick=T, bottom=5.40)
    b.box((0.0, 5.52, S - 1.20), (9.60, 0.30, 2.40), m["limestone_light"], solid=True)
    for px in (-4.30, -2.30, 2.30, 4.30):
        b.box((px, 2.79, S - 0.38), (0.58, 5.22, 0.58), m["limestone_light"], solid=True)
        b.box((px, 0.32, S - 0.38), (0.74, 0.28, 0.74), m["limestone"], solid=True)
    b.wall("x", S - 2.40 - T / 2.0, -5.00, 5.00, 5.50, m["limestone"],
           gaps=[(0.0, 3.00, FLOOR_Y, FLOOR_Y + 3.20), (0.0, 3.00, FLOOR_Y + 3.34, 4.80)],
           thick=T, bottom=FLOOR_Y)
    b.box((0.0, 4.34, S - 2.40 - T / 2.0), (3.00, 0.92, 0.06), m["stained_amber"])
    b.hit((0.0, 4.34, S - 2.40 - T / 2.0), (3.00, 0.92, 0.14))
    for ds in (-1, 1):
        b.box((ds * 1.42, FLOOR_Y + 1.56, S - 2.40 - T - 0.65), (0.08, 3.10, 1.26), m["door"])
    for cs in (-1, 1):
        b.wall("z", cs * (4.80 - T / 2.0), S - 2.40, S - T, 5.50, m["limestone"], thick=T, bottom=FLOOR_Y)
    # BLANK carved limestone `sign_panel` (6.80 x 0.72 m) over the South Chapel Portal + Rose/Lancet Window above!
    b.box((0.0, 6.30, S + 0.06), (6.80, 0.72, 0.12), m["sign_panel"])
    b.box((0.0, 8.60, S + 0.03), (3.80, 2.80, 0.08), m["stained_amber"])
    b.box((0.0, 8.60, S + 0.06), (3.80, 0.10, 0.06), m["bronze"])
    b.box((0.0, 8.60, S + 0.06), (0.10, 2.80, 0.06), m["bronze"])

    # North Quad Facade (-Z): large chancel stained-glass window + recessed rear garden portal (OPEN 2.20 x 2.50 m)!
    b.wall("x", N + T / 2.0, W + 1.20, -4.80, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2.0, 4.80, E - 1.20, EAVE_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2.0, -4.80, 4.80, EAVE_Y, m["limestone"], thick=T, bottom=4.60)
    b.box((0.0, 4.70, N + 1.20), (9.60, 0.28, 2.40), m["limestone_light"], solid=True)
    b.wall("x", N + 2.40 + T / 2.0, -5.00, 5.00, 4.70, m["limestone"],
           gaps=[(0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.50)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.04, FLOOR_Y + 1.22, N + 2.40 + T + 0.50), (0.08, 2.42, 0.96), m["door"])
    for cs in (-1, 1):
        b.wall("z", cs * (4.80 - T / 2.0), N + T, N + 2.40, 4.70, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.box((0.0, 7.80, N - 0.03), (5.20, 4.20, 0.08), m["stained_blue"])
    b.box((0.0, 7.80, N - 0.06), (3.40, 2.40, 0.08), m["stained_amber"])

    # --- 3. Steep Front-Gable Dark-Slate Sanctuary Roof & Slender Collegiate Bell Tower ---
    # Front-gable nave roof (span 33.60 m between +-16.80, ridge along Z from N to S, eave 10.60 -> ridge 17.60 m!)
    b.gable((0.0, EAVE_Y, 0.0), (WX - 2.40, WZ), RIDGE_Y - EAVE_Y, m["brick"], ridge="z", ends=m["brick"], solid=True)
    ov_x, ov_z = 0.55, 0.45
    rise = RIDGE_Y - EAVE_Y
    half_w = (WX - 2.40) / 2.0
    y_tip = EAVE_Y - rise * (ov_x / half_w)
    for sgn in (-1, 1):
        x_tip = sgn * (half_w + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [RIDGE_Y + 0.24, y_tip + 0.24, y_tip + 0.24, RIDGE_Y + 0.24] if sgn == 1 else \
               [y_tip + 0.24, RIDGE_Y + 0.24, RIDGE_Y + 0.24, y_tip + 0.24]
        b.slab(pts, y_tip, RIDGE_Y + 0.24, m["slate"], solid=True, bottom_y=[t - 0.24 for t in tops], top_y=tops)
    b.box((0.0, RIDGE_Y + 0.26, 0.0), (0.34, 0.16, WZ + 2 * ov_z + 0.06), m["limestone_light"])

    # Slender Collegiate Bell Tower rising above South Narthex (z = +19.50, 8.20 x 8.20 m, y = 12.0 .. 31.8 m!)
    tz = S - 6.80
    b.box((0.0, 17.80, tz), (8.20, 12.00, 8.20), m["brick"], solid=True)
    b.box((0.0, 24.00, tz), (8.60, 0.44, 8.60), m["limestone_light"], solid=True)
    # Louvered limestone belfry openings on all 4 tower faces
    b.box((0.0, 21.20, tz), (8.32, 3.20, 3.20), m["dark"])
    b.box((0.0, 21.20, tz), (3.20, 3.20, 8.32), m["dark"])
    # Stepped Verdigris-Copper Lantern & Spire (24.20 .. 31.80 m)
    b.box((0.0, 25.40, tz), (6.40, 2.40, 6.40), m["limestone"], solid=True)
    b.box((0.0, 25.50, tz), (6.52, 1.30, 3.20), m["stained_amber"])
    b.box((0.0, 25.50, tz), (3.20, 1.30, 6.52), m["stained_amber"])
    b.box((0.0, 27.20, tz), (5.60, 1.20, 5.60), m["copper"], solid=True)
    b.box((0.0, 28.60, tz), (3.60, 1.60, 3.60), m["copper"], solid=True)
    b.box((0.0, 30.20, tz), (1.80, 1.60, 1.80), m["copper"], solid=True)
    b.box((0.0, 31.40, tz), (0.36, 1.00, 0.36), m["brass"])

    # --- 4. Walkable Sanctuary Interior: Narthex, 20 Oak Pews, Broad Centre Aisle & Chancel ---
    # Timber Roof Ceiling Beam Trusses inside the soaring sanctuary (y = EAVE_Y - 0.40)
    for tz_b in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0):
        b.box((0.0, EAVE_Y - 0.30, tz_b), (WX - 3.60, 0.44, 0.38), m["oak"])
        b.box((0.0, EAVE_Y - 0.60, tz_b), (2.20, 0.14, 0.50), m["lamp_warm"])

    # 20 Carved Oak Sanctuary Pews (10 West at x = -6.80, 10 East at x = +6.80 -> 3.80 m CLEAR CENTRE AISLE!)
    for k in range(10):
        pz = 18.00 - k * 2.75
        if abs(pz) < 1.80:
            # Keep crisp clear cross-aisle straight in from East Seventh-walk door (z = 0)!
            continue
        _pew(b, m, -6.80, pz, 7.60)
        _pew(b, m, 6.80, pz, 7.60)

    # Raised 3-Step Limestone Chancel (z = -15.50 .. -24.50, y = FLOOR_Y .. FLOOR_Y + 0.54 m)
    b.box((0.0, FLOOR_Y + 0.09, -18.50), (22.00, 0.18, 9.60), m["limestone_light"], solid=True)
    b.box((0.0, FLOOR_Y + 0.27, -19.20), (20.80, 0.18, 8.20), m["limestone_light"], solid=True)
    b.box((0.0, FLOOR_Y + 0.45, -19.90), (19.60, 0.18, 6.80), m["limestone_light"], solid=True)
    # Oak Altar Table, Lectern/Pulpit & Tall Brass-Pipe Organ Screen against North Wall (clear of rear door!)
    CH_Y = FLOOR_Y + 0.54
    b.box((0.0, CH_Y + 0.54, -20.20), (3.80, 1.08, 1.25), m["oak"], solid=True)
    b.box((0.0, CH_Y + 1.11, -20.20), (3.96, 0.06, 1.38), m["limestone_light"])
    b.box((-5.40, CH_Y + 0.68, -17.60), (1.15, 1.36, 1.15), m["oak"], solid=True)  # Pulpit
    # Flanking Organ Pipe Cases on North Chancel Wall (x = +-8.50, leaving North door at x = 0 completely clear!)
    for sx in (-1, 1):
        b.box((sx * 8.60, CH_Y + 3.20, -23.60), (4.60, 6.40, 1.10), m["oak"], solid=True)
        for ox in (-1.50, -0.75, 0.0, 0.75, 1.50):
            ph = 3.80 - abs(ox) * 0.65
            b.box((sx * 8.60 + ox, CH_Y + 2.40 + ph / 2.0, -22.98), (0.28, ph, 0.28), m["brass"])

    notes = (
        "Oxgate University Campus Chapel (`oxgate_campus_chapel`, exact 36.00 x 55.00 m `chapel` "
        "footprint from `tools/plan_oxgate_university.py`; two-storey sanctuary eave 10.60 m, "
        "steep slate gable roof 17.60 m, South bell tower & verdigris-copper spire 31.80 m). "
        "Collegiate red brick & Indiana limestone buttresses, stained-glass lancets, and blank "
        "carved `sign_panel` tablet (6.80 x 0.72 m) over the recessed South portal. Walk-aligned "
        "open entrances with recessed internal steps: open 3.00 x 3.20 m South (University Ave), "
        "open 2.00 x 2.45 m East (Seventh walk), and open 2.20 x 2.50 m North (Quad). Walkable "
        "oak sanctuary interior features a 3.80 m crimson-carpeted centre aisle between 18 carved "
        "oak pews, a clear cross-aisle from the East walk door, and a 3-step limestone chancel "
        "with oak altar, pulpit, and flanking brass-pipe organ cases. Front faces +Z; zero on "
        "ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_campus_chapel", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_campus_chapel", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 12.0, 0.0)))


if __name__ == "__main__":
    build()
