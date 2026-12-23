"""Oxgate Medical Campus: Four-Storey Philanthropic Hospital Wing (`oxgate_hospital_wing`, 70.00 x 33.00 m).

Built to the exact 70.00 x 33.00 m `wing` rectangle in `tools/plan_oxgate_crossroads.py`
(x = -6150..-6080, z = 7735..7768; staff parking & University Ave to South +Z, emergency wing
to North -Z, main hospital to West -X; stands independently within its rectangle).

Features:
  * Exact wall footprint: 70.00 x 33.00 m (four storeys, parapet 17.60 m, level 4 cm wheelchair-
    accessible floor; zero projection outside wall/coping envelope).
  * Modern Midwest philanthropic hospital pavilion in warm cream limestone precast, champagne-
    bronze ribbon curtain glazing across all 4 storeys, and TWO prominent blank `sign_panel`
    surfaces for the game's donor name: a monumental crowning donor frieze (24.00 x 1.65 m)
    high on the South (+Z) parapet and an entrance sign board (12.00 x 0.90 m) above the South
    recessed portico.
  * Level zero-step open entrances: recessed 1.80 m South (+Z) entry loggia with open 2.80 x
    2.65 m double doors, plus open 2.40 x 2.50 m North (-Z) and West (-X) campus doors.
  * Walkable ground-floor Pavilion Lobby: terrazzo atrium with walnut concierge desk, blank
    bronze-framed donor wall, 2 calm lounge seating groups, planters, and a 3-door shut elevator
    bank; upper 3 storeys are closed shells.

Front faces +Z (University Ave / parking); zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#e2ddd1",         # Warm architectural cream-limestone precast cladding
    "precast_dark": "#c4beb0",    # Pilasters & coping
    "bronze": "#61513d",          # Champagne-bronze curtain-wall mullions & donor trim
    "sign_panel": "#f6f3eb",      # Prominent blank donor name frieze & entry sign panel
    "glass": "#213340",
    "concrete": "#90908b",
    "terrazzo": "#e4dfd4",        # Bright pavilion atrium terrazzo floor
    "carpet": "#69736b",          # Soft moss-grey lounge carpet
    "walnut": "#6b4a30",          # Concierge desk & coffee tables
    "chair": "#4c635c",           # Calm pavilion lounge seating
    "steel": "#848d96",           # Shut 3-car hospital elevator bank
    "plaster": "#f2efe8",
    "foliage": "#3d6b47",
    "door": "#423a32",
    "roof": "#474a4e",
    "lamp_warm": "#fff3d6",
}

WX, WZ = 70.00, 33.00             # Exact 70.00 x 33.00 m `wing` rectangle
W, E = -WX / 2.0, WX / 2.0        # -35.00 .. +35.00
N, S = -WZ / 2.0, WZ / 2.0        # -16.50 .. +16.50
T = 0.38
FLOOR_Y = 0.04
F2_Y = 4.60
PARAPET_Y = 17.60


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1):
    cx, w, yc, h = (x0 + x1) / 2.0, x1 - x0, (y0 + y1) / 2.0, y1 - y0
    b.box((cx, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x0 + w * k / steps, yc, z_face + sgn * 0.05), (0.08, h, 0.08), m["bronze"])


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1):
    cz, w, yc, h = (z0 + z1) / 2.0, z1 - z0, (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, cz), (0.08, h, w), m["glass"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x_face + sgn * 0.05, yc, z0 + w * k / steps), (0.08, h, 0.08), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "bronze", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_hospital_wing")
    b.first = m["precast"]

    # --- 1. Level Concrete Foundation (-0.45 .. +0.04 m) & Terrazzo Pavilion Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 3.60, 0.024, WZ - 3.60), m["terrazzo"])

    # --- 2. Four-Storey Cream-Precast Pavilion Envelope & Prominent Blank Donor Name Panels ---
    # South Main Front (+Z, University Ave / parking): recessed 1.80 m sheltered loggia with OPEN 2.80 x 2.65 m doors!
    z_in_s = S - 1.80
    b.wall("x", S - T / 2.0, W, -7.00, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, 7.00, E, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, -7.00, 7.00, PARAPET_Y, m["precast"], thick=T, bottom=4.20)
    b.box((0.0, 4.32, (z_in_s + S) / 2.0), (14.00, 0.26, 1.80), m["precast"], solid=True)
    for cx in (-6.40, -2.50, 2.50, 6.40):
        b.box((cx, (FLOOR_Y + 4.20) / 2.0, S - 0.34), (0.50, 4.20 - FLOOR_Y, 0.50), m["precast_dark"], solid=True)
    b.wall("x", z_in_s - T / 2.0, -7.20, 7.20, 4.30, m["precast"],
           gaps=[(-4.30, 2.40, 0.25, 3.60), (0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.65),
                 (0.0, 2.80, FLOOR_Y + 2.77, 3.60), (4.30, 2.40, 0.25, 3.60)],
           thick=T, bottom=FLOOR_Y)
    for sx in (-4.30, 4.30):
        b.box((sx, 1.925, z_in_s - T / 2.0), (2.40, 3.35, 0.05), m["glass"])
        b.hit((sx, 1.925, z_in_s - T / 2.0), (2.40, 3.35, 0.12))
    b.box((0.0, 3.20, z_in_s - T / 2.0), (2.80, 0.80, 0.05), m["glass"])
    b.hit((0.0, 3.20, z_in_s - T / 2.0), (2.80, 0.80, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.32, FLOOR_Y + 1.30, z_in_s - T - 0.58), (0.06, 2.56, 1.12), m["door"])
    for cs in (-1, 1):
        b.wall("z", cs * (7.00 - T / 2.0), z_in_s, S - T, 4.30, m["precast"], thick=T, bottom=FLOOR_Y)
    # MONUMENTAL BLANK DONOR NAME FRIEZE (`sign_panel`, 24.00 x 1.65 m) high on the 4th-storey parapet crown!
    b.box((0.0, 16.30, S + 0.06), (24.00, 1.65, 0.14), m["sign_panel"])
    b.box((0.0, 15.38, S + 0.04), (24.40, 0.16, 0.12), m["bronze"])
    b.box((0.0, 17.22, S + 0.04), (24.40, 0.16, 0.12), m["bronze"])
    # Secondary BLANK entrance sign board (12.00 x 0.90 m) above South loggia + warm soffit light
    b.box((0.0, 4.95, S + 0.05), (12.00, 0.90, 0.12), m["sign_panel"])
    b.box((0.0, 4.40, S + 0.03), (WX - 0.10, 0.22, 0.08), m["bronze"])
    b.box((0.0, 4.16, (z_in_s + S) / 2.0), (4.80, 0.05, 0.45), m["lamp_warm"])
    # 4 Storeys of Continuous Champagne-Bronze Ribbon Windows on South Front
    for y0, y1 in ((1.05, 3.55), (5.80, 7.90), (9.00, 11.10), (12.20, 14.30)):
        _ribbon_x(b, m, -33.0, -8.5, S, 1, y0, y1)
        _ribbon_x(b, m, 8.5, 33.0, S, 1, y0, y1)
    for y0, y1 in ((6.00, 7.90), (9.00, 11.10), (12.20, 14.30)):
        _ribbon_x(b, m, -5.8, 5.8, S, 1, y0, y1)

    # North Wall (-Z, facing Emergency wing): OPEN 2.40 x 2.50 m campus exit (0.00) + 4 storeys of windows
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["precast"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.50)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.14, FLOOR_Y + 1.22, N + T + 0.52), (0.06, 2.42, 1.00), m["door"])
    for y0, y1 in ((1.05, 3.55), (5.80, 7.90), (9.00, 11.10), (12.20, 14.30)):
        _ribbon_x(b, m, -33.0, -3.5, N, -1, y0, y1)
        _ribbon_x(b, m, 3.5, 33.0, N, -1, y0, y1)

    # West (-35.00, facing Hospital) & East (+35.00) Walls: OPEN 2.40 x 2.50 m West campus door (0.00)
    b.wall("z", W + T / 2.0, N + T, S - T, PARAPET_Y, m["precast"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.50)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((W + T + 0.52, FLOOR_Y + 1.22, ds * 1.14), (1.00, 2.42, 0.06), m["door"])
    b.wall("z", E - T / 2.0, N + T, S - T, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
    for sgn, xf in ((-1, W), (1, E)):
        for y0, y1 in ((5.80, 7.90), (9.00, 11.10), (12.20, 14.30)):
            _ribbon_z(b, m, -13.5, 13.5, xf, sgn, y0, y1)
        _ribbon_z(b, m, -13.5, -3.5, xf, sgn, 1.05, 3.55)
        _ribbon_z(b, m, 3.5, 13.5, xf, sgn, 1.05, 3.55)

    # Parapet Coping (solid since 2026-12-23: its lip, 6 to 11 cm past the wall, had nothing under it), Closed Upper 3 Storeys Slab & Roof Deck
    b.box((0.0, PARAPET_Y + 0.12, S - 0.19), (WX + 0.22, 0.24, 0.50), m["precast_dark"], solid=True)
    b.box((0.0, PARAPET_Y + 0.12, N + 0.19), (WX + 0.22, 0.24, 0.50), m["precast_dark"], solid=True)
    for xf in (W + 0.19, E - 0.19):
        b.box((xf, PARAPET_Y + 0.12, 0.0), (0.50, 0.24, WZ - 0.78), m["precast_dark"], solid=True)
    b.box((0.0, F2_Y, 0.0), (WX - 4.00, 0.34, WZ - 4.00), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.55, 0.0), (WX - 2 * T, 0.32, WZ - 2 * T), m["roof"], solid=True)

    # --- 3. Walkable Ground-Floor Pavilion Lobby (x = -14..+14, z = -16..+14.5) + West Corridor ---
    # Closed East inpatient support core (x > +14.0) with 3 shut brushed-steel hospital elevators!
    b.wall("z", 14.00, N + T, S - T, F2_Y, m["plaster"], thick=0.26, bottom=FLOOR_Y)
    for ez in (-5.0, 0.0, 5.0):
        b.box((13.84, FLOOR_Y + 1.20, ez), (0.06, 2.40, 1.70), m["steel"])
    # Closed West clinical suites flanking a clear 4.80 m corridor straight out to West campus door (-35.0)!
    for sz in (-1, 1):
        b.wall("z", -14.00, 2.40 if sz > 0 else N + T, S - T if sz > 0 else -2.40, F2_Y, m["plaster"], thick=0.26, bottom=FLOOR_Y)
        b.wall("x", sz * 2.40, W + T, -14.00, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
    # Walnut Concierge Desk & Blank Bronze Donor Recognition Wall tucked cleanly East (+8.20, z = +1.50 -> 11 m clear center!)
    b.box((8.20, FLOOR_Y + 0.52, 1.50), (1.15, 1.04, 6.40), m["walnut"], solid=True)
    b.box((8.20, FLOOR_Y + 1.07, 1.50), (1.30, 0.06, 6.56), m["precast"])
    b.box((-13.82, FLOOR_Y + 1.85, 8.20), (0.08, 1.70, 5.20), m["bronze"])
    b.box((-13.76, FLOOR_Y + 1.85, 8.20), (0.04, 1.40, 4.80), m["sign_panel"])
    # Two calm pavilion lounge seating clusters on West-South & West-North flanks
    for lz in (-8.20, 8.20):
        b.box((-7.60, FLOOR_Y + 0.014, lz), (4.60, 0.014, 4.40), m["carpet"])
        for sx in (-1.30, 1.30):
            for sz in (-1.15, 1.15):
                b.box((-7.60 + sx, FLOOR_Y + 0.42, lz + sz), (0.76, 0.84, 0.76), m["chair"], solid=True)
        b.box((-7.60, FLOOR_Y + 0.26, lz), (1.20, 0.46, 0.86), m["walnut"], solid=True)
    # Warm pavilion ceiling lights
    for lx in (-7.5, 0.0, 7.5):
        for lz in (-10.0, 0.0, 10.0):
            b.box((lx, F2_Y - 0.18, lz), (2.40, 0.06, 2.40), m["lamp_warm"])

    notes = (
        "Oxgate Medical Campus 4-storey Philanthropic Hospital Wing (`oxgate_hospital_wing`, exact "
        "70.00 x 33.00 m `wing` footprint from `tools/plan_oxgate_crossroads.py`; parapet 17.60 m; "
        "level 4 cm floor; stands independently within rectangle). Warm cream limestone precast & "
        "champagne-bronze 4-storey ribbon glazing featuring a monumental blank donor `sign_panel` "
        "frieze (24.00 x 1.65 m) crowning the South (+Z) parapet plus an entrance `sign_panel` "
        "(12.00 x 0.90 m). Level open doors: recessed 1.80 m South portico (2.80 x 2.65 m) plus "
        "North (-Z) and West (-X) campus doors (2.40 x 2.50 m). Walkable terrazzo Pavilion Lobby "
        "with walnut concierge desk, blank donor wall, lounge seating, and 3-car shut elevator bank; "
        "upper 3 storeys are closed shells. Front faces +Z; zero on ground. Solid collider: "
        "`solid-colonly`."
    )
    record = oc.export("oxgate_hospital_wing", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_hospital_wing", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 8.2, 0.0)))


if __name__ == "__main__":
    build()
