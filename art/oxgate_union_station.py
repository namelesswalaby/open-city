"""Oxgate Landmark: Union Station (85.00 x 40.00 m), grand brick-and-limestone passenger depot
with street-side headhouse doors, vaulted waiting room with oak benches, clock tower, and open train shed.

Run with:  python3 art/build.py oxgate_union_station
Writes mods/base/models/oxgate_union_station.glb and art/data/oxgate_union_station.json.

A classic 1900s Midwest Romanesque / Beaux-Arts Union Station linking downtown to the rail corridor:
  * Footprint: 85.00 m wide along X (-42.50 .. +42.50) by 40.00 m deep along Z (-20.00 .. +20.00).
  * Street-side Headhouse (+Z = +2.00 .. +20.00, 85.00 x 18.00 m): tall central gabled waiting-hall
    pavilion (44 m wide, ridge 17.60 m) flanked by two-storey red-brick & Indiana-limestone wings
    (ridge 12.60 m), crowned by a 29.8 m four-faced brick station clock tower with steep slate spire.
  * Street-side entrance (+Z): iron-and-glass porte-cochere canopy sheltering three open walk-in
    entrance doorways (3.20 x 3.40 m each, swung-in oak `door` leaves) beneath a blank carved stone
    sign panel (`sign_panel`).
  * Walkable Grand Waiting Room: terrazzo-floored hall with 12 back-to-back oak waiting benches,
    brass-grilled ticket office counter, overhead departures board, and three wide 4.60 m open
    concourse archways opening straight through to the tracks.
  * Platforms side (-Z = -20.00 .. +2.00, 85.00 x 22.00 m): completely open passenger platform
    deck with tactile safety edge beneath a soaring steel-truss train-shed canopy with a continuous
    skylight monitor ridge (zero enclosure walls on the platform side).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (street front faces +Z,
open platforms face -Z). Zero on ground at the centre of the 85.00 x 40.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8d4337",
    "brick_dark": "#6b3128",
    "limestone": "#d6cfc0",
    "limestone_light": "#e5e0d4",
    "slate": "#3a424a",
    "copper": "#4e8770",
    "steel": "#2e403d",
    "iron": "#292d30",
    "brass": "#caa145",
    "glass": "#243540",
    "skylight": "#8ba4b0",
    "clock_face": "#f3ecd9",
    "sign_panel": "#e7e0d0",
    "concrete": "#9a9890",
    "safety": "#d4a635",
    "terrazzo": "#dcd6c8",
    "terrazzo_dark": "#6e685f",
    "oak": "#694529",
    "door": "#54311e",
    "plaster": "#ebe5d8",
    "board": "#1f2529",
    "dark": "#1b1d1f",
}

WX, WZ = 85.00, 40.00
W, E = -WX / 2, WX / 2             # -42.50 .. +42.50
N, S = -WZ / 2, WZ / 2             # -20.00 .. +20.00
HEAD_N = 2.00                      # Headhouse north wall (z = +2.00 .. +20.00 = 18.0 m deep)
HALL_W, HALL_E = -22.00, 22.00     # Central grand waiting hall (44.0 m wide)
T = 0.48

FLOOR_Y = 0.12
WING_EAVE_Y = 9.20
HALL_EAVE_Y = 12.40


def _bench(b, m, cx, cz):
    """Classic double-sided Midwest oak station waiting bench (4.20 m long, back-to-back)."""
    b.box((cx, FLOOR_Y + 0.24, cz), (4.20, 0.44, 1.36), m["oak"], solid=True)
    b.box((cx, FLOOR_Y + 0.78, cz), (4.20, 0.68, 0.16), m["oak"], solid=True)
    for ax in (-2.06, 0.0, 2.06):
        b.box((cx + ax, FLOOR_Y + 0.56, cz), (0.10, 0.22, 1.38), m["iron"])


def _win_s(b, m, x, z_face, sgn, y0, y1, w=1.60):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.08, z_face + sgn * 0.07), (w + 0.26, 0.16, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.12, z_face + sgn * 0.06), (w + 0.30, 0.24, 0.16), m["limestone_light"])
    b.box((x, yc, z_face - sgn * 0.08), (w, 0.07, 0.06), m["iron"])
    b.box((x, yc, z_face - sgn * 0.08), (0.07, h, 0.06), m["iron"])


def _clock_dial(b, m, cx, cy, cz, axis, sgn, r=1.15):
    if axis == "z":
        b.box((cx, cy, cz + sgn * 0.04), (r * 2.15, r * 2.15, 0.10), m["iron"])
        b.box((cx, cy, cz + sgn * 0.08), (r * 1.90, r * 1.90, 0.08), m["clock_face"])
        b.beam((cx, cy, cz + sgn * 0.13), (cx - sgn * r * 0.55, cy + r * 0.35, cz + sgn * 0.13), 0.11, 0.07, m["iron"])
        b.beam((cx, cy, cz + sgn * 0.14), (cx + sgn * r * 0.68, cy + r * 0.42, cz + sgn * 0.14), 0.08, 0.07, m["iron"])
    else:
        b.box((cx + sgn * 0.04, cy, cz), (0.10, r * 2.15, r * 2.15), m["iron"])
        b.box((cx + sgn * 0.08, cy, cz), (0.08, r * 1.90, r * 1.90), m["clock_face"])
        b.beam((cx + sgn * 0.13, cy, cz), (cx + sgn * 0.13, cy + r * 0.35, cz - sgn * r * 0.55), 0.11, 0.07, m["iron"])
        b.beam((cx + sgn * 0.14, cy, cz), (cx + sgn * 0.14, cy + r * 0.42, cz + sgn * r * 0.68), 0.08, 0.07, m["iron"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "terrazzo")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_union_station")
    b.first = m["brick"]

    # --- Full-Site Concrete Platform & Headhouse Foundation Slab (-0.45 .. +0.12 m) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Yellow tactile platform safety stripe along the open north trackside edge (z = -19.60)
    b.box((0.0, FLOOR_Y + 0.012, N + 0.45), (WX - 0.40, 0.024, 0.48), m["safety"])
    # Grand waiting room terrazzo floor with dark border inlay
    b.box((0.0, FLOOR_Y + 0.012, (HEAD_N + S) / 2), (HALL_E - HALL_W - 0.80, 0.024, S - HEAD_N - 0.80), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.024, (HEAD_N + S) / 2), (34.00, 0.014, 11.60), m["terrazzo_dark"])
    b.box((0.0, FLOOR_Y + 0.034, (HEAD_N + S) / 2), (32.80, 0.014, 10.40), m["terrazzo"])

    # --- Central Grand Waiting Hall Pavilion (x = -22.0 .. +22.0, z = +2.0 .. +20.0, eave 12.4 m) ---
    # South Street Front (+Z = +20.00): 3 HUGE open walk-in entrances (-6, 0, +6) + tall clerestory windows!
    street_doors = (-6.0, 0.0, 6.0)
    hall_side_xs = (-17.6, -13.2, 13.2, 17.6)
    s_gaps = [(dx, 3.20, FLOOR_Y, FLOOR_Y + 3.40) for dx in street_doors]
    s_gaps += [(x, 2.20, 1.40, 4.40) for x in hall_side_xs]
    s_gaps += [(x, 2.40, 6.20, 10.60) for x in (-17.6, -13.2, -6.0, 0.0, 6.0, 13.2, 17.6)]
    b.wall("x", S - T / 2, HALL_W, HALL_E, HALL_EAVE_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Limestone plinth along south front broken cleanly at the 3 open street doors
    for x0, x1 in ((HALL_W, -7.65), (-4.35, -1.65), (1.65, 4.35), (7.65, HALL_E)):
        b.box(((x0 + x1) / 2, 0.62, S + 0.04), (x1 - x0, 1.00, 0.14), m["limestone"])
    # Swung-in oak `door` leaves & limestone surrounds on the 3 open street doorways
    for dx in street_doors:
        b.box((dx, FLOOR_Y + 3.56, S + 0.08), (3.70, 0.34, 0.24), m["limestone_light"])
        for ds in (-1, 1):
            b.box((dx + ds * 1.50, FLOOR_Y + 1.66, S - T - 0.72), (0.08, 3.30, 1.38), m["door"])
    for ux in hall_side_xs:
        _win_s(b, m, ux, S, 1, 1.40, 4.40, w=2.20)
    for ux in (-17.6, -13.2, -6.0, 0.0, 6.0, 13.2, 17.6):
        _win_s(b, m, ux, S, 1, 6.20, 10.60, w=2.40)
    # Blank carved limestone station sign panel centered above the street canopy
    b.box((0.0, 5.25, S + 0.08), (15.60, 1.10, 0.16), m["limestone_light"])
    b.box((0.0, 5.25, S + 0.14), (14.80, 0.84, 0.08), m["sign_panel"])

    # North Concourse Wall of Waiting Hall (z = +2.00): 3 HUGE 4.60 x 4.20 m open walk-through archways to platforms!
    conc_doors = (-12.0, 0.0, 12.0)
    n_gaps = [(dx, 4.60, FLOOR_Y, FLOOR_Y + 4.20) for dx in conc_doors]
    n_gaps += [(x, 2.40, 6.20, 10.60) for x in (-17.6, -12.0, -6.0, 0.0, 6.0, 12.0, 17.6)]
    b.wall("x", HEAD_N + T / 2, HALL_W, HALL_E, HALL_EAVE_Y, m["brick"], gaps=n_gaps, thick=T, bottom=FLOOR_Y)
    for dx in conc_doors:
        b.box((dx, FLOOR_Y + 4.38, HEAD_N - 0.06), (5.10, 0.36, 0.22), m["limestone_light"])
    for ux in (-17.6, -12.0, -6.0, 0.0, 6.0, 12.0, 17.6):
        _win_s(b, m, ux, HEAD_N, -1, 6.20, 10.60, w=2.40)

    # Waiting Hall End Walls (x = -22.00 & +22.00) & Limestone Belt/Cornice
    for sgn, xf in ((-1, HALL_W), (1, HALL_E)):
        b.box((xf - sgn * (T / 2), (FLOOR_Y + HALL_EAVE_Y) / 2, (HEAD_N + S) / 2),
              (T, HALL_EAVE_Y - FLOOR_Y, S - HEAD_N), m["brick"], solid=True)
    b.box((0.0, 5.80, (HEAD_N + S) / 2), (HALL_E - HALL_W + 0.36, 0.28, S - HEAD_N + 0.36), m["limestone_light"])
    b.box((0.0, HALL_EAVE_Y, (HEAD_N + S) / 2), (HALL_E - HALL_W + 0.90, 0.44, S - HEAD_N + 0.90), m["limestone_light"])
    # Pitched dark-slate roof over central waiting hall (y = 12.40 .. 17.60 m) + grand front entrance gable
    b.gable((0.0, HALL_EAVE_Y + 0.10, (HEAD_N + S) / 2), (HALL_E - HALL_W + 0.80, S - HEAD_N + 1.00),
            5.20, m["slate"], ridge="x", ends=m["brick"])
    b.gable((0.0, HALL_EAVE_Y + 0.10, S - 4.00), (19.00, 9.20), 4.60, m["slate"], ridge="z", ends=m["limestone_light"])
    # Waiting hall interior ceiling at y = 12.00 m + exposed timber/steel roof trusses
    b.box((0.0, HALL_EAVE_Y - 0.30, (HEAD_N + S) / 2), (HALL_E - HALL_W - 0.80, 0.30, S - HEAD_N - 0.80), m["plaster"], solid=True)
    for tx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        b.box((tx, HALL_EAVE_Y - 0.65, (HEAD_N + S) / 2), (0.34, 0.48, S - HEAD_N - 1.00), m["oak"])

    # --- Projecting Iron-and-Glass Street-Side Porte-Cochere Canopy (+Z = +20.00 .. +23.20, y = 4.20 m) ---
    b.box((0.0, 4.35, S + 1.60), (18.80, 0.34, 3.20), m["steel"], solid=True)
    b.box((0.0, 4.56, S + 1.60), (19.10, 0.12, 3.40), m["brass"])
    b.box((0.0, 4.65, S + 1.60), (17.20, 0.08, 2.20), m["skylight"])
    for cx in (-8.80, -3.20, 3.20, 8.80):
        b.box((cx, (FLOOR_Y + 4.20) / 2, S + 2.95), (0.26, 4.20 - FLOOR_Y, 0.26), m["iron"], solid=True)
        b.box((cx, FLOOR_Y + 0.36, S + 2.95), (0.48, 0.72, 0.48), m["limestone"], solid=True)

    # --- Flanking Two-Storey Brick Headhouse Wings (West -42.5..-22.0 & East +22.0..+42.5, z = +2..+20) ---
    for sgn, x0, x1 in ((-1, W, HALL_W), (1, HALL_E, E)):
        xm = (x0 + x1) / 2
        ww = x1 - x0               # 20.50 m
        b.box((xm, (FLOOR_Y + WING_EAVE_Y) / 2, (HEAD_N + S) / 2), (ww, WING_EAVE_Y - FLOOR_Y, S - HEAD_N), m["brick"], solid=True)
        # Limestone plinth, mid belt course & cornice on wings
        b.box((xm, 0.62, (HEAD_N + S) / 2), (ww + 0.16, 1.00, S - HEAD_N + 0.16), m["limestone"])
        b.box((xm, 4.90, (HEAD_N + S) / 2), (ww + 0.24, 0.24, S - HEAD_N + 0.24), m["limestone_light"])
        b.box((xm, WING_EAVE_Y, (HEAD_N + S) / 2), (ww + 0.60, 0.38, S - HEAD_N + 0.60), m["limestone_light"])
        # Hipped dark-slate roof over each wing (y = 9.20 .. 12.60 m)
        b.seen.prism((xm, -(HEAD_N + S) / 2, WING_EAVE_Y + 0.10, ww + 0.60, S - HEAD_N + 0.80),
                     (xm, -(HEAD_N + S) / 2, 12.60, ww - 6.00, 0.20), m["slate"])
        b.solid.prism((xm, -(HEAD_N + S) / 2, WING_EAVE_Y + 0.10, ww + 0.60, S - HEAD_N + 0.80),
                      (xm, -(HEAD_N + S) / 2, 12.60, ww - 6.00, 0.20), b.first)
        # Rhythmic wing windows on South (+Z) and North (-Z) walls (2 floors x 4 bays)
        wing_xs = [x0 + 3.25 + k * 4.65 for k in range(4)]
        for wy0, wy1 in ((1.65, 3.85), (5.70, 7.90)):
            for ux in wing_xs:
                # Skip ground-floor south window occupied by clock tower on East wing
                if sgn == 1 and ux < 27.5:
                    continue
                b.box((ux, (wy0 + wy1) / 2, S + 0.03), (1.70, wy1 - wy0, 0.08), m["glass"])
                b.box((ux, wy0 - 0.08, S + 0.08), (1.94, 0.16, 0.18), m["limestone_light"])
                b.box((ux, wy1 + 0.12, S + 0.07), (1.98, 0.24, 0.16), m["limestone_light"])
                b.box((ux, (wy0 + wy1) / 2, HEAD_N - 0.03), (1.70, wy1 - wy0, 0.08), m["glass"])
                b.box((ux, wy0 - 0.08, HEAD_N - 0.08), (1.94, 0.16, 0.18), m["limestone_light"])
                b.box((ux, wy1 + 0.12, HEAD_N - 0.07), (1.98, 0.24, 0.16), m["limestone_light"])
        # Wing outer end walls (W = -42.50, E = +42.50): baggage doors & upper windows
        xf = W if sgn == -1 else E
        b.box((xf + sgn * 0.04, FLOOR_Y + 1.50, 11.00), (0.14, 3.00, 3.20), m["door"])
        b.box((xf + sgn * 0.08, FLOOR_Y + 3.14, 11.00), (0.22, 0.26, 3.60), m["limestone_light"])
        for uz in (6.50, 11.00, 15.50):
            b.box((xf + sgn * 0.03, 6.80, uz), (0.08, 2.20, 1.65), m["glass"])
            b.box((xf + sgn * 0.08, 5.62, uz), (0.18, 0.16, 1.88), m["limestone_light"])
            b.box((xf + sgn * 0.07, 8.02, uz), (0.16, 0.24, 1.92), m["limestone_light"])

    # --- Signature Brick & Limestone Station Clock Tower (x = +24.2, z = +16.6, y = 0 .. 29.8 m) ---
    TX, TZ = 24.20, 16.60
    b.box((TX, 11.40, TZ), (6.40, 22.80, 6.40), m["brick"], solid=True)
    for sx in (-3.05, 3.05):
        for sz in (-3.05, 3.05):
            b.box((TX + sx, 11.40, TZ + sz), (0.62, 22.80, 0.62), m["limestone"])
    for ty in (12.80, 17.60, 22.60):
        b.box((TX, ty, TZ), (7.00, 0.38, 7.00), m["limestone_light"])
    # Clock dials on all 4 tower faces (y = 20.10 m)
    for sgn in (-1, 1):
        _clock_dial(b, m, TX, 20.10, TZ + sgn * 3.20, "z", sgn, r=1.18)
        _clock_dial(b, m, TX + sgn * 3.20, 20.10, TZ, "x", sgn, r=1.18)
    # Tower belfry louver openings (y = 15.20 m)
    for sgn in (-1, 1):
        b.box((TX, 15.20, TZ + sgn * 3.22), (1.80, 2.40, 0.14), m["iron"])
        b.box((TX + sgn * 3.22, 15.20, TZ), (0.14, 2.40, 1.80), m["iron"])
    # Steep pyramidal slate clock-tower spire & copper finial (y = 22.80 .. 29.80 m)
    b.seen.prism((TX, -TZ, 22.80, 6.80, 6.80), (TX, -TZ, 28.40, 0.30, 0.30), m["slate"])
    b.solid.prism((TX, -TZ, 22.80, 6.80, 6.80), (TX, -TZ, 28.40, 0.30, 0.30), b.first)
    b.seen.lathe((TX, -TZ), [(28.20, 0.35), (28.70, 0.14), (29.80, 0.0)], 8, m["copper"])

    # --- Open-Sided Steel-Truss Train Shed Canopy over Platforms (-Z = -19.0 .. +2.0, 84.0 m wide!) ---
    SHED_W = 83.60
    SHED_Z0, SHED_Z1 = -18.80, HEAD_N
    SHED_ZM = (SHED_Z0 + SHED_Z1) / 2   # -8.40
    SHED_D = SHED_Z1 - SHED_Z0          # 20.80 m
    SHED_EAVE_Y = 6.20
    SHED_RIDGE_Y = 9.80
    # Two rows of riveted dark-green steel platform columns (ZERO enclosing walls on platforms side!)
    col_xs = (-38.0, -25.5, -13.0, 0.0, 13.0, 25.5, 38.0)
    for cx in col_xs:
        for cz in (-15.80, -6.20):
            b.box((cx, (FLOOR_Y + SHED_EAVE_Y) / 2, cz), (0.34, SHED_EAVE_Y - FLOOR_Y, 0.34), m["steel"], solid=True)
            b.box((cx, FLOOR_Y + 0.30, cz), (0.56, 0.60, 0.56), m["concrete"], solid=True)
        # Overhead open steel roof truss chords & diagonals spanning North-South across platforms
        b.box((cx, SHED_EAVE_Y + 0.12, SHED_ZM), (0.28, 0.32, SHED_D), m["steel"])
        b.beam((cx, SHED_EAVE_Y + 0.18, SHED_Z0), (cx, SHED_RIDGE_Y, SHED_ZM), 0.24, 0.28, m["steel"])
        b.beam((cx, SHED_EAVE_Y + 0.18, SHED_Z1), (cx, SHED_RIDGE_Y, SHED_ZM), 0.24, 0.28, m["steel"])
    # Longitudinal purlin fascia beams along north platform edge & train shed roof shell + skylight monitor
    b.box((0.0, SHED_EAVE_Y + 0.20, SHED_Z0), (SHED_W, 0.55, 0.32), m["steel"])
    b.box((0.0, SHED_EAVE_Y + 0.20, -6.20), (SHED_W, 0.42, 0.28), m["steel"])
    # Sloped steel train shed roof planes with raised central glazed skylight monitor ridge!
    b.slab([(-SHED_W / 2, SHED_ZM), (SHED_W / 2, SHED_ZM), (SHED_W / 2, SHED_Z0), (-SHED_W / 2, SHED_Z0)],
           SHED_EAVE_Y, SHED_EAVE_Y, m["slate"], solid=True,
           top_y=[SHED_RIDGE_Y + 0.22, SHED_RIDGE_Y + 0.22, SHED_EAVE_Y + 0.38, SHED_EAVE_Y + 0.38],
           bottom_y=[SHED_RIDGE_Y, SHED_RIDGE_Y, SHED_EAVE_Y + 0.16, SHED_EAVE_Y + 0.16])
    b.slab([(-SHED_W / 2, SHED_Z1), (SHED_W / 2, SHED_Z1), (SHED_W / 2, SHED_ZM), (-SHED_W / 2, SHED_ZM)],
           SHED_EAVE_Y, SHED_EAVE_Y, m["slate"], solid=True,
           top_y=[SHED_EAVE_Y + 0.38, SHED_EAVE_Y + 0.38, SHED_RIDGE_Y + 0.22, SHED_RIDGE_Y + 0.22],
           bottom_y=[SHED_EAVE_Y + 0.16, SHED_EAVE_Y + 0.16, SHED_RIDGE_Y, SHED_RIDGE_Y])
    # Raised glass skylight clerestory monitor running the full 80 m length of the train shed ridge
    b.box((0.0, SHED_RIDGE_Y + 0.72, SHED_ZM), (76.00, 1.05, 4.20), m["skylight"])
    b.gable((0.0, SHED_RIDGE_Y + 1.24, SHED_ZM), (77.00, 4.80), 0.90, m["steel"], ridge="x", ends=m["steel"])

    # --- Walkable Waiting Room Interior: 12 Oak Benches, Ticket Office, Departures Board & Platform Benches ---
    # 12 back-to-back oak waiting benches in 2 symmetrical flanks (leaving wide 8 m central hall clear!)
    for bx in (-14.50, -8.50, 8.50, 14.50):
        for bz in (6.80, 11.20, 15.60):
            _bench(b, m, bx, bz)
    # Ornate Oak & Brass Ticket Office Counter built against the west waiting-room wall
    b.box((HALL_W + 1.40, FLOOR_Y + 0.56, 11.00), (1.20, 1.12, 10.60), m["oak"], solid=True)
    b.box((HALL_W + 1.40, FLOOR_Y + 1.16, 11.00), (1.36, 0.10, 10.80), m["limestone_light"], solid=True)
    b.box((HALL_W + 1.94, FLOOR_Y + 2.30, 11.00), (0.10, 0.16, 10.60), m["brass"])
    for tz in (6.20, 8.60, 11.00, 13.40, 15.80):
        b.box((HALL_W + 1.94, FLOOR_Y + 1.74, tz), (0.08, 1.08, 0.08), m["brass"])
    # Large Brass-Framed Departures Board hung above the central platform archway inside the waiting room
    b.box((0.0, 6.20, HEAD_N + 0.56), (6.40, 2.20, 0.16), m["brass"])
    b.box((0.0, 6.20, HEAD_N + 0.64), (6.00, 1.88, 0.08), m["board"])
    # Open platform benches tucked neatly along the inner steel column line
    for px in (-20.0, -6.5, 6.5, 20.0):
        _bench(b, m, px, -6.20)

    notes = (
        "Oxgate Union Station (85.00 x 40.00 m footprint; headhouse ridge 17.60 m, clock tower finial "
        "29.80 m). 1900s Midwest red-brick and Indiana-limestone passenger depot with three street-side "
        "open walk-in doors (3.20 x 3.40 m) beneath an iron-and-glass porte-cochere canopy and blank "
        "stone sign frieze, a vaulted terrazzo waiting room furnished with 12 back-to-back oak waiting "
        "benches, brass-grilled ticket counter, and departures board, three 4.60 m open concourse "
        "archways, and a completely open platforms side (-Z) sheltered by an 83.6 m steel-truss train "
        "shed canopy with skylight monitor. Street front faces +Z; open platforms face -Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_union_station", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_union_station", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
