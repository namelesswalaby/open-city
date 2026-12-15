"""Oxgate Medical Campus: Main Regional Hospital (`oxgate_hospital`, 160.00 x 68.00 m, five storeys).

Built to the exact 160.00 x 68.00 m `hospital` rectangle in `tools/plan_oxgate_crossroads.py`
(x = -6320..-6160, z = 7700..7768; Visitor Parking & University Ave to South +Z, Station St &
Medical Offices to North -Z, Emergency & Hospital Wing to East +X; stands independently within
its rectangle).

Features:
  * Exact footprint: 160.00 x 68.00 m (two-storey diagnostic podium 160.00 x 68.00 m to 9.40 m,
    crowned by a five-storey central inpatient tower 136.00 x 36.00 m to 22.80 m, rooftop
    mechanical penthouse, and an elevated rooftop helipad deck with crisp H marking to 24.40 m).
  * Architectural Midwest regional hospital in pale limestone precast, cobalt healthcare accent
    bands, and continuous five-storey patient-room ribbon windows, with two prominent blank
    `sign_panel` boards: a 32.00 x 1.85 m crowning tower frieze and an 18.00 x 1.05 m visitor
    canopy sign on the South (+Z) front.
  * Integrated 7.50 m deep x 4.40 m tall sheltered South Visitor Drop-Off Porte-Cochere strictly
    inside the 160 x 68 m rectangle (6.60 m clear drive-under lane width, verified clear of the
    Borg 220 collision, mirrors and exit probes).
  * Zero-step (4 cm) level open visitor & campus entrances:
    - South (+Z, Visitor Parking): twin open 3.20 x 2.75 m main visitor portals (-6.00, +6.00).
    - North (-Z, Station St): open 2.80 x 2.65 m double doors (0.00).
    - East (+X, Hospital Wing side): open 2.60 x 2.55 m campus doors (0.00).
  * Walkable Grand Public Hospital Lobby (52 x 58 m): pale terrazzo concourse, 12 m walnut-and-
    limestone Visitor Information Desk, West Gift Shop & Cafe counter, 4 tranquil visitor lounge
    islands with planters, 6-car shut main elevator bank, and wide clear corridors to North &
    East doors; upper 4 storeys are closed shells.

Front faces +Z (Visitor Parking / University Ave); zero on ground at centre. Solid collider:
`solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#e4e1d8",         # Clean regional-hospital limestone precast panels
    "precast_dark": "#c2beb3",    # Vertical piers & parapet coping
    "cobalt": "#234f78",          # Hospital civic cobalt-blue accent bands
    "sign_panel": "#f7f5ee",      # Blank crowning tower & visitor canopy sign boards
    "glass": "#1f3240",
    "mullion": "#48525c",
    "concrete": "#8e908c",        # Sheltered visitor drop-off pad & helipad deck
    "terrazzo": "#e3e0d8",        # Grand public hospital lobby terrazzo floor
    "carpet": "#5c6f78",          # Tranquil visitor lounge rugs
    "walnut": "#6b492e",          # Main information desk, gift shop & tables
    "chair": "#34546b",           # Visitor waiting seating
    "steel": "#848e98",           # 6-car main elevator bank & mechanical louvers
    "plaster": "#f2efe8",
    "foliage": "#3d6b47",         # Lobby indoor greenery planters
    "heli_pad": "#4a5056",        # Rooftop helipad asphalt/concrete circle deck
    "heli_mark": "#e8c43a",       # Crisp yellow/white helipad safety border & H
    "door": "#3b444d",
    "roof": "#46494d",
    "lamp_warm": "#fff3d6",
    "lamp_cool": "#eff6ff",
}

WX, WZ = 160.00, 68.00            # Exact 160.00 x 68.00 m `hospital` rectangle
W, E = -WX / 2.0, WX / 2.0        # -80.00 .. +80.00
N, S = -WZ / 2.0, WZ / 2.0        # -34.00 .. +34.00
PORTE_Z = S - 7.50                # Main South lobby wall set back 7.50 m (+26.50) under porte-cochere!
TOW_W, TOW_E = -68.00, 68.00      # 5-storey Inpatient Tower (136.00 x 36.00 m) centered above podium
TOW_N, TOW_S = -18.00, 18.00
T = 0.42
FLOOR_Y = 0.04                    # Level zero-step wheelchair & visitor entry
CANOPY_CLEAR = 4.40               # 4.40 m clear overhead drive-under drop-off canopy
F2_Y = 4.80
PODIUM_H = 9.40                   # 2-storey diagnostic podium
TOWER_H = 22.80                   # 5-storey inpatient tower parapet


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1):
    cx, w, yc, h = (x0 + x1) / 2.0, x1 - x0, (y0 + y1) / 2.0, y1 - y0
    b.box((cx, yc, z_face + sgn * 0.09), (w, h, 0.10), m["glass"])
    steps = max(2, int(w // 3.40))
    for k in range(1, steps):
        b.box((x0 + w * k / steps, yc, z_face + sgn * 0.15), (0.10, h, 0.08), m["mullion"])


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1):
    cz, w, yc, h = (z0 + z1) / 2.0, z1 - z0, (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.09, yc, cz), (0.10, h, w), m["glass"])
    steps = max(2, int(w // 3.40))
    for k in range(1, steps):
        b.box((x_face + sgn * 0.15, yc, z0 + w * k / steps), (0.08, h, 0.10), m["mullion"])


def _lounge_island(b, m, cx, cz):
    b.box((cx, FLOOR_Y + 0.014, cz), (5.80, 0.014, 4.80), m["carpet"])
    for sx in (-1.75, 1.75):
        for sz in (-1.30, 1.30):
            b.box((cx + sx, FLOOR_Y + 0.42, cz + sz), (0.82, 0.84, 0.82), m["chair"], solid=True)
    b.box((cx, FLOOR_Y + 0.26, cz), (1.55, 0.46, 0.96), m["walnut"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_hospital")
    b.first = m["precast"]

    # --- 1. Concrete Foundation (-0.45 .. +0.04 m) & Grand Public Lobby Terrazzo Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, -3.50), (WX - 2 * T, 0.024, WZ - 8.20), m["terrazzo"])

    # --- 2. Two-Storey Diagnostic Podium (160.00 x 68.00 m, height 9.40 m) & South Porte-Cochere ---
    # South Podium Flanking Wings (-80..-24 and +24..+80 flush at S = +34.00)
    b.wall("x", S - T / 2.0, W, -24.00, PODIUM_H, m["precast"], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, 24.00, E, PODIUM_H, m["precast"], thick=T, bottom=FLOOR_Y)
    for y0, y1 in ((1.10, 3.60), (5.80, 8.10)):
        _ribbon_x(b, m, -77.5, -26.5, S, 1, y0, y1)
        _ribbon_x(b, m, 26.5, 77.5, S, 1, y0, y1)
    # Central Recessed South Main Visitor Entrance (x = -24..+24, wall at PORTE_Z = +26.50 -> 7.50 m sheltered drive-under!)
    # Twin OPEN 3.20 x 2.75 m Visitor Double Portals at x = -6.00 & +6.00 + expansive lobby glass!
    s_in_gaps = [
        (-16.00, 10.40, 0.35, 3.80),
        (-6.00, 3.20, FLOOR_Y, FLOOR_Y + 2.75),
        (-6.00, 3.20, FLOOR_Y + 2.88, 3.80),
        (0.00, 5.40, 0.35, 3.80),
        (6.00, 3.20, FLOOR_Y, FLOOR_Y + 2.75),
        (6.00, 3.20, FLOOR_Y + 2.88, 3.80),
        (16.00, 10.40, 0.35, 3.80),
    ]
    b.wall("x", PORTE_Z - T / 2.0, -24.20, 24.20, PODIUM_H, m["precast"], gaps=s_in_gaps, thick=T, bottom=FLOOR_Y)
    for wx, ww in ((-16.00, 10.40), (0.00, 5.40), (16.00, 10.40)):
        b.box((wx, 2.075, PORTE_Z - T / 2.0), (ww, 3.45, 0.06), m["glass"])
        b.hit((wx, 2.075, PORTE_Z - T / 2.0), (ww, 3.45, 0.14))
    for dx in (-6.00, 6.00):
        b.box((dx, 3.36, PORTE_Z - T / 2.0), (3.20, 0.88, 0.06), m["glass"])
        b.hit((dx, 3.36, PORTE_Z - T / 2.0), (3.20, 0.88, 0.14))
        for ds in (-1, 1):
            b.box((dx + ds * 1.52, FLOOR_Y + 1.35, PORTE_Z - T - 0.62), (0.07, 2.66, 1.18), m["door"])
    _ribbon_x(b, m, -22.0, 22.0, PORTE_Z, 1, 5.80, 8.10)
    # Recessed courtyard return cheek walls (x = +-24.00, z = +26.50..+34.00, ONLY above canopy y = 4.40..9.40 -> OPEN drive-through!)
    for sgn in (-1, 1):
        b.wall("z", sgn * (24.00 - T / 2.0), PORTE_Z, S - T, PODIUM_H, m["precast"], thick=T, bottom=CANOPY_CLEAR)
    # Sheltered Visitor Drop-Off Porte-Cochere Canopy (x = -24..+24, z = +26.50..+34.00, 4.40 m clear tall, 6.60 m clear lane!)
    for px in (-23.50, -10.50, 10.50, 23.50):
        b.box((px, (FLOOR_Y + CANOPY_CLEAR) / 2.0, S - 0.42), (0.80, CANOPY_CLEAR - FLOOR_Y, 0.80), m["precast"], solid=True)
        b.box((px, FLOOR_Y + 0.45, S - 0.42), (0.92, 0.90, 0.92), m["cobalt"])
    b.box((0.0, CANOPY_CLEAR + 0.65, (PORTE_Z + S) / 2.0), (48.00, 1.30, S - PORTE_Z), m["precast"], solid=True)
    b.box((0.0, CANOPY_CLEAR + 0.24, S + 0.03), (48.10, 0.34, 0.08), m["cobalt"])
    b.box((0.0, CANOPY_CLEAR + 0.88, S + 0.05), (18.00, 1.05, 0.12), m["sign_panel"])  # Blank Visitor Canopy Sign!
    for lx in (-14.0, -6.0, 6.0, 14.0):
        b.box((lx, CANOPY_CLEAR - 0.04, (PORTE_Z + S) / 2.0), (4.20, 0.06, 0.65), m["lamp_warm"])

    # North Podium Wall (-34.00, facing Station St / Medical Offices): OPEN 2.80 x 2.65 m double doors (0.00)
    b.wall("x", N + T / 2.0, W, E, PODIUM_H, m["precast"],
           gaps=[(0.0, 2.80, FLOOR_Y, FLOOR_Y + 2.65)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.32, FLOOR_Y + 1.30, N + T + 0.58), (0.07, 2.56, 1.12), m["door"])
    for y0, y1 in ((1.10, 3.60), (5.80, 8.10)):
        _ribbon_x(b, m, -77.5, -4.5, N, -1, y0, y1)
        _ribbon_x(b, m, 4.5, 77.5, N, -1, y0, y1)

    # West (-80.00) & East (+80.00, facing Hospital Wing) Podium Walls: OPEN 2.60 x 2.55 m East campus door (0.00)!
    b.wall("z", W + T / 2.0, N + T, S - T, PODIUM_H, m["precast"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, PODIUM_H, m["precast"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.55)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((E - T - 0.56, FLOOR_Y + 1.25, ds * 1.22), (1.08, 2.46, 0.07), m["door"])
    for sgn, xf in ((-1, W), (1, E)):
        _ribbon_z(b, m, -31.0, 31.0, xf, sgn, 5.80, 8.10)
        _ribbon_z(b, m, -31.0, -4.5, xf, sgn, 1.10, 3.60)
        _ribbon_z(b, m, 4.5, 31.0, xf, sgn, 1.10, 3.60)

    # Podium Roof Deck, Cobalt Belt & Coping (2nd-floor ceiling slab F2_Y = 4.80 m)
    b.box((0.0, F2_Y, -3.50), (WX - 2 * T, 0.34, WZ - 8.20), m["plaster"], solid=True)
    b.box((0.0, PODIUM_H - 0.45, -3.50), (WX - 2 * T, 0.34, WZ - 8.20), m["roof"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 52.00, PODIUM_H - 0.45, 30.25), (55.60, 0.34, 7.20), m["roof"], solid=True)
    b.box((0.0, PODIUM_H + 0.12, N + 0.21), (WX + 0.24, 0.24, 0.54), m["precast_dark"])
    for sx in (-1, 1):
        b.box((sx * 52.00, PODIUM_H + 0.12, S - 0.21), (56.20, 0.24, 0.54), m["precast_dark"])
    for xf in (W + 0.21, E - 0.21):
        b.box((xf, PODIUM_H + 0.12, 0.0), (0.54, 0.24, WZ - 0.84), m["precast_dark"])

    # --- 3. Soaring 5-Storey Central Inpatient Tower (136.00 x 36.00 m, y = 9.0 .. 22.8 m) + Rooftop Helipad ---
    # Closed 3rd/4th/5th inpatient shell (top at TOWER_H - 0.35 so roof deck & parapet sit cleanly above with zero z-fighting!)
    b.box((0.0, (PODIUM_H + TOWER_H - 0.35) / 2.0, 0.0), (TOW_E - TOW_W, TOWER_H - 0.35 - PODIUM_H, TOW_S - TOW_N), m["precast"], solid=True)
    # Tower perimeter parapet walls (y = TOWER_H - 0.35 .. TOWER_H) framing the recessed roof deck cleanly
    b.box((0.0, TOWER_H - 0.175, TOW_S - 0.22), (TOW_E - TOW_W, 0.35, 0.44), m["precast"], solid=True)
    b.box((0.0, TOWER_H - 0.175, TOW_N + 0.22), (TOW_E - TOW_W, 0.35, 0.44), m["precast"], solid=True)
    b.box((TOW_W + 0.22, TOWER_H - 0.175, 0.0), (0.44, 0.35, TOW_S - TOW_N - 0.88), m["precast"], solid=True)
    b.box((TOW_E - 0.22, TOWER_H - 0.175, 0.0), (0.44, 0.35, TOW_S - TOW_N - 0.88), m["precast"], solid=True)
    # 3 Upper Inpatient Ribbon-Window Storeys wrapping all 4 faces of the 136 x 36 m Tower!
    for y0, y1 in ((10.60, 12.70), (14.20, 16.30), (17.80, 19.90)):
        for sgn, zf in ((1, TOW_S), (-1, TOW_N)):
            _ribbon_x(b, m, TOW_W + 3.0, TOW_E - 3.0, zf, sgn, y0, y1)
        for sgn, xf in ((-1, TOW_W), (1, TOW_E)):
            _ribbon_z(b, m, TOW_N + 3.0, TOW_S - 3.0, xf, sgn, y0, y1)
    # Cobalt Hospital Crown Band & MONUMENTAL BLANK TOWER `sign_panel` (32.00 x 1.85 m) facing South (+Z)!
    b.box((0.0, 20.55, TOW_S + 0.10), (TOW_E - TOW_W + 0.12, 0.36, 0.12), m["cobalt"])
    b.box((0.0, 20.55, TOW_N - 0.10), (TOW_E - TOW_W + 0.12, 0.36, 0.12), m["cobalt"])
    b.box((0.0, 21.68, TOW_S + 0.14), (32.00, 1.85, 0.16), m["sign_panel"])
    # Tower Parapet Coping & Cleanly Separated Roof Deck (top at TOWER_H - 0.10, 25 cm above precast core!)
    b.box((0.0, TOWER_H + 0.14, TOW_S - 0.22), (TOW_E - TOW_W + 0.30, 0.28, 0.56), m["precast_dark"])
    b.box((0.0, TOWER_H + 0.14, TOW_N + 0.22), (TOW_E - TOW_W + 0.30, 0.28, 0.56), m["precast_dark"])
    for xf in (TOW_W + 0.22, TOW_E - 0.22):
        b.box((xf, TOWER_H + 0.14, 0.0), (0.56, 0.28, TOW_S - TOW_N - 0.88), m["precast_dark"])
    b.box((0.0, TOWER_H - 0.22, 0.0), (TOW_E - TOW_W - 0.90, 0.24, TOW_S - TOW_N - 0.90), m["roof"], solid=True)

    # Rooftop Mechanical Penthouse (West-Center, 36 x 14 m, y = 22.8..25.6 m) & Elevated Hospital Helipad (East, 18 x 18 m!)
    b.box((-26.00, 24.20, 0.0), (36.00, 2.80, 14.00), m["precast_dark"], solid=True)
    b.box((-26.00, 24.30, 7.04), (26.00, 1.40, 0.12), m["steel"])
    # Elevated Helipad Platform (x = +38.0, z = 0.0, y = 24.10 m) with crisp yellow H marking!
    hx = 38.00
    b.box((hx, 23.40, 0.0), (14.00, 1.20, 14.00), m["steel"], solid=True)
    b.box((hx, 24.15, 0.0), (18.00, 0.32, 18.00), m["heli_pad"], solid=True)
    # Crisp Yellow Helipad Perimeter Border & Giant H
    b.box((hx, 24.33, 7.80), (16.40, 0.04, 0.45), m["heli_mark"])
    b.box((hx, 24.33, -7.80), (16.40, 0.04, 0.45), m["heli_mark"])
    b.box((hx - 7.80, 24.33, 0.0), (0.45, 0.04, 15.20), m["heli_mark"])
    b.box((hx + 7.80, 24.33, 0.0), (0.45, 0.04, 15.20), m["heli_mark"])
    b.box((hx - 2.60, 24.33, 0.0), (1.10, 0.04, 8.40), m["heli_mark"])
    b.box((hx + 2.60, 24.33, 0.0), (1.10, 0.04, 8.40), m["heli_mark"])
    b.box((hx, 24.33, 0.0), (4.40, 0.04, 1.10), m["heli_mark"])

    # --- 4. Walkable Grand Public Hospital Lobby (x = -26..+26, z = -33..+26) & East Campus Corridor ---
    # Closed Diagnostic West Wing (x < -26) & East Clinical Wing (x > +26, with a wide 5.2 m corridor out to East door +80!)
    b.wall("z", -26.00, N + T, PORTE_Z - T, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
    for sz in (-1, 1):
        b.wall("z", 26.00, 2.60 if sz > 0 else N + T, PORTE_Z - T if sz > 0 else -2.60, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
        b.wall("x", sz * 2.60, 26.00, E - T, F2_Y, m["plaster"], thick=0.26, bottom=FLOOR_Y)
    # 6-Car Main Elevator Bank along East Lobby Core Wall (x = +25.84, z = -22..-8 & +8..+22)
    for ez in (-18.0, -14.0, -10.0, 10.0, 14.0, 18.0):
        b.box((25.82, FLOOR_Y + 1.25, ez), (0.06, 2.50, 1.80), m["steel"])

    # Sweeping 12.0 m Walnut & Limestone Main Visitor Information Desk (centered at x = 0, z = +10.5 -> twin 14 m wide side aisles!)
    b.box((0.0, FLOOR_Y + 0.54, 10.50), (11.60, 1.08, 1.35), m["walnut"], solid=True)
    b.box((0.0, FLOOR_Y + 1.11, 10.50), (11.80, 0.06, 1.50), m["precast"])
    b.box((0.0, FLOOR_Y + 1.65, 9.75), (4.60, 0.90, 0.08), m["cobalt"])  # Blank info header

    # West Lobby Hospital Gift Shop & Coffee Bar tucked against x = -25.0 (z = -6..+14)
    b.box((-22.50, FLOOR_Y + 0.50, 4.00), (1.10, 1.00, 12.50), m["walnut"], solid=True)
    b.box((-22.50, FLOOR_Y + 1.03, 4.00), (1.24, 0.06, 12.66), m["precast"])
    b.box((-25.40, FLOOR_Y + 1.20, 4.00), (0.75, 2.40, 11.00), m["walnut"], solid=True)

    # 4 Tranquil Visitor Lounge Seating Islands flanking the grand central lobby concourse (clear 12+ m aisles!)
    _lounge_island(b, m, -14.00, 14.00)
    _lounge_island(b, m, 14.00, 14.00)
    _lounge_island(b, m, -14.00, -12.00)
    _lounge_island(b, m, 14.00, -12.00)
    # Lobby Greenery Planters flanking main visitor entrances
    for px in (-12.5, 0.0, 12.5):
        b.box((px, FLOOR_Y + 0.36, 22.00), (0.95, 0.72, 0.95), m["precast"], solid=True)
        b.box((px, FLOOR_Y + 0.98, 22.00), (1.08, 0.60, 1.08), m["foliage"])

    # Warm & Bright Public Hospital Lobby Lighting
    for lx in (-16.0, -6.0, 6.0, 16.0):
        for lz in (-22.0, -10.0, 2.0, 16.0):
            b.box((lx, F2_Y - 0.20, lz), (3.00, 0.08, 2.40), m["lamp_warm"])
    for lx in (38.0, 56.0, 70.0):
        b.box((lx, F2_Y - 0.20, 0.0), (4.20, 0.08, 1.20), m["lamp_cool"])

    notes = (
        "Oxgate Medical Campus Main Regional Hospital (`oxgate_hospital`, exact 160.00 x 68.00 m "
        "`hospital` footprint from `tools/plan_oxgate_crossroads.py`; two-storey 9.40 m podium + "
        "five-storey 22.80 m central inpatient tower + rooftop mechanical penthouse & marked 18 m "
        "helipad at 24.40 m; level 4 cm floor). Pale limestone precast & cobalt accent bands with "
        "continuous 5-storey ribbon windows and two blank `sign_panel` boards (32.00 x 1.85 m "
        "crowning tower frieze, 18.00 x 1.05 m South visitor canopy). Sheltered 7.50 m deep x "
        "4.40 m tall drive-under South Visitor Porte-Cochere strictly inside 160 x 68 m (6.60 m "
        "clear lane, verified with Borg 220). Open level entrances: twin 3.20 x 2.75 m South "
        "visitor portals (-6.0, +6.0), open 2.80 x 2.65 m North (Station St) and open 2.60 x "
        "2.55 m East (Hospital Wing) doors. Walkable 52 x 58 m Grand Public Lobby with 12 m walnut "
        "Visitor Desk, West Gift Shop/Cafe, 4 lounge islands, planters, and 6-car shut elevator "
        "bank; upper 4 storeys are closed shells. Front faces +Z; zero on ground. Solid collider: "
        "`solid-colonly`."
    )
    record = oc.export("oxgate_hospital", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_hospital", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 11.0, 0.0)))


if __name__ == "__main__":
    build()
