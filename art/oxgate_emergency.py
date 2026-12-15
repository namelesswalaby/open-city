"""Oxgate Medical Campus: Emergency Department (`oxgate_emergency`, 50.00 x 62.00 m, two storeys).

Built to the exact 50.00 x 62.00 m `emergency` rectangle in `tools/plan_oxgate_crossroads.py`
(x = -6150..-6100, z = 7668..7730; Station Street & ER_DOOR directly to North -Z; hospital
blocks nearby to West/South without assuming connections).

Features:
  * Exact footprint: 50.00 x 62.00 m (two-storey main Emergency block 50.00 x 54.00 m at
    z = -23.0..+31.0, parapet 9.40 m, paired with an integrated 8.00 m deep drive-through
    ambulance canopy at z = -31.0..-23.0 strictly inside the 50 x 62 m rectangle).
  * Orientation matches `plan_oxgate_crossroads.py` at 0 deg rotation:
    - North (-Z) faces Station Street with an unmistakable red emergency canopy band, blank
      `sign_panel` (16.00 x 1.05 m), and a wide 7.00 m x 4.40 m clear drive-through ambulance
      lane (verified against the Borg 220: 1.98 x 5.90 m collision, 2.73 m mirrors, 1.90 m tall,
      +/-2.25 m exit probes -> 2.50 m overhead & >1.25 m/side exit margin!).
    - Two zero-step (4 cm) level North entrances under the canopy: open 3.20 x 2.75 m Ambulance
      Gurney Bay doors (-8.00) and open 2.80 x 2.65 m Walk-In ER Patient doors (+8.00).
    - South (+Z) campus side: open 2.60 x 2.55 m transfer doorway (0.00).
  * Walkable ground floor: East ER Waiting Room & glass-shielded Triage Desk, West Gurney Bay
    corridor with 2 open Trauma/Exam bays (stainless carts & exam stretchers), and wide clear
    gurney routes straight through to the South exit; 2nd storey is a closed shell.

Station Street & Ambulance Canopy face -Z; Hospital campus side faces +Z. Zero on ground at
centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#e5e3dc",         # Clean institutional hospital white precast concrete
    "precast_dark": "#c4c1b8",
    "er_red": "#b02a2a",          # Unmistakable emergency-department crimson fascia & bumpers
    "sign_panel": "#f7f6f2",      # Blank Station Street emergency canopy sign panel
    "glass": "#203442",
    "mullion": "#48515a",
    "concrete": "#8e908d",        # Drive-through ambulance lane concrete pad
    "terrazzo": "#e3e5e6",        # Seamless wipe-clean ER terrazzo floor
    "triage_blue": "#365773",     # Triage desk & ER waiting chairs
    "steel": "#8e98a2",           # Stainless trauma carts, bollards & door frames
    "stretcher": "#d4dce0",       # Exam gurney mattresses
    "curtain": "#9bb3b8",         # Trauma bay privacy dividers
    "plaster": "#f2f3f0",
    "door": "#3b444d",
    "roof": "#474a4e",
    "lamp_cool": "#eff7ff",
}

WX, WZ = 50.00, 62.00             # Exact 50.00 x 62.00 m `emergency` rectangle
W, E = -WX / 2.0, WX / 2.0        # -25.00 .. +25.00
N, S = -WZ / 2.0, WZ / 2.0        # -31.00 (Station St) .. +31.00 (Campus side)
ER_WALL_N = -23.00                # Main building North wall set back 8.00 m for full drive-through ambulance canopy!
T = 0.36
FLOOR_Y = 0.04                    # Level zero-step flush roll-in gurney & wheelchair floor
CANOPY_CLEAR = 4.40               # 4.40 m clear overhead height under ambulance canopy (2.50 m above Borg 220!)
F2_Y = 4.50
PARAPET_Y = 9.40


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1):
    cx, w, yc, h = (x0 + x1) / 2.0, x1 - x0, (y0 + y1) / 2.0, y1 - y0
    b.box((cx, yc, z_face + sgn * 0.02), (w, h, 0.08), m["glass"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x0 + w * k / steps, yc, z_face + sgn * 0.05), (0.08, h, 0.08), m["mullion"])


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1):
    cz, w, yc, h = (z0 + z1) / 2.0, z1 - z0, (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.02, yc, cz), (0.08, h, w), m["glass"])
    steps = max(2, int(w // 2.80))
    for k in range(1, steps):
        b.box((x_face + sgn * 0.05, yc, z0 + w * k / steps), (0.08, h, 0.08), m["mullion"])


def build():
    oc.reset()
    shiny = ("glass", "steel", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_emergency")
    b.first = m["precast"]

    # --- 1. Concrete Pad (-0.45 .. +0.04 m) Covering Full 50 x 62 m & ER Terrazzo Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, (ER_WALL_N + S) / 2.0), (WX - 2 * T, 0.024, S - ER_WALL_N - 2 * T), m["terrazzo"])

    # --- 2. Integrated Drive-Through Ambulance Canopy (z = -31.00 .. -23.00, 7.00 m Clear Lane x 4.40 m Tall!) ---
    # 4 Bold Precast & Red Bumper Piers along outer North curb (z = -30.62 -> 7.26 m clear inside to ER_WALL_N!)
    # Piers at x = -24.50, -11.50, +11.50, +24.50 -> massive 22.0 m central open pull-in & 7.00 m open E/W drive-through!
    for px in (-24.50, -11.50, 11.50, 24.50):
        b.box((px, (FLOOR_Y + CANOPY_CLEAR) / 2.0, N + 0.38), (0.76, CANOPY_CLEAR - FLOOR_Y, 0.76), m["precast"], solid=True)
        b.box((px, FLOOR_Y + 0.55, N + 0.38), (0.86, 1.10, 0.86), m["er_red"])
    # Heavy Insulated Ambulance Canopy Deck (y = 4.40 .. 5.85 m) spanning exact 50.00 m x 8.00 m!
    b.box((0.0, CANOPY_CLEAR + 0.72, (N + ER_WALL_N) / 2.0), (WX, 1.44, ER_WALL_N - N), m["precast"], solid=True)
    # Unmistakable Emergency Crimson Fascia Band wrapping North, West & East canopy edges!
    b.box((0.0, CANOPY_CLEAR + 0.32, N - 0.03), (WX + 0.08, 0.48, 0.08), m["er_red"])
    b.box((W - 0.03, CANOPY_CLEAR + 0.32, (N + ER_WALL_N) / 2.0), (0.08, 0.48, ER_WALL_N - N + 0.06), m["er_red"])
    b.box((E + 0.03, CANOPY_CLEAR + 0.32, (N + ER_WALL_N) / 2.0), (0.08, 0.48, ER_WALL_N - N + 0.06), m["er_red"])
    # Prominent BLANK Station Street `sign_panel` (16.00 x 1.05 m) centered on the ambulance canopy fascia!
    b.box((0.0, CANOPY_CLEAR + 1.05, N - 0.05), (16.00, 1.05, 0.12), m["sign_panel"])
    # Bright under-canopy emergency arrival lighting strips
    for lx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        b.box((lx, CANOPY_CLEAR - 0.04, (N + ER_WALL_N) / 2.0), (4.20, 0.06, 0.65), m["lamp_cool"])

    # --- 3. Two-Storey Main Emergency Department Block (z = -23.00 .. +31.00, height 9.40 m) ---
    # North ER Wall (z = -23.00, sheltered under ambulance canopy):
    #   OPEN 3.20 x 2.75 m Ambulance Gurney Bay Doors (-8.00) + OPEN 2.80 x 2.65 m Walk-In Patient Doors (+8.00)!
    n_gaps = [
        (-8.00, 3.20, FLOOR_Y, FLOOR_Y + 2.75),
        (8.00, 2.80, FLOOR_Y, FLOOR_Y + 2.65),
        (8.00, 2.80, FLOOR_Y + 2.77, 3.60),
        (16.50, 8.20, 0.45, 3.55),
    ]
    b.wall("x", ER_WALL_N + T / 2.0, W, E, PARAPET_Y, m["precast"], gaps=n_gaps, thick=T, bottom=FLOOR_Y)
    b.box((16.50, 2.00, ER_WALL_N + T / 2.0), (8.20, 3.10, 0.05), m["glass"])
    b.hit((16.50, 2.00, ER_WALL_N + T / 2.0), (8.20, 3.10, 0.12))
    b.box((8.00, 3.20, ER_WALL_N + T / 2.0), (2.80, 0.80, 0.05), m["glass"])
    b.hit((8.00, 3.20, ER_WALL_N + T / 2.0), (2.80, 0.80, 0.12))
    # Open double doors swung inward + red emergency header stripes over both portals
    for dx, dw, dh in ((-8.00, 3.20, 2.75), (8.00, 2.80, 2.65)):
        b.box((dx, FLOOR_Y + dh + 0.18, ER_WALL_N - 0.03), (dw + 0.80, 0.24, 0.08), m["er_red"])
        for ds in (-1, 1):
            b.box((dx + ds * (dw / 2.0 - 0.08), FLOOR_Y + dh / 2.0, ER_WALL_N + T + 0.62), (0.06, dh - 0.08, 1.18), m["door"])
    # Second-storey North ribbon windows above canopy roof
    _ribbon_x(b, m, -22.0, 22.0, ER_WALL_N, -1, 6.25, 8.15)

    # South Hospital-Campus Wall (z = +31.00): OPEN 2.60 x 2.55 m campus transfer doorway (0.00)
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["precast"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.55)], thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 1.24, FLOOR_Y + 1.25, S - T - 0.56), (0.06, 2.46, 1.08), m["door"])
    _ribbon_x(b, m, -22.0, -4.5, S, 1, 1.25, 3.45)
    _ribbon_x(b, m, 4.5, 22.0, S, 1, 1.25, 3.45)
    _ribbon_x(b, m, -22.0, 22.0, S, 1, 5.75, 8.05)

    # West (-25.00) & East (+25.00) Walls (z = -23.00 .. +31.00)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), ER_WALL_N + T, S - T, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
        _ribbon_z(b, m, -19.0, 27.0, xf, sgn, 5.75, 8.05)
        if sgn == 1:
            _ribbon_z(b, m, -19.0, 5.0, xf, sgn, 1.25, 3.45)

    # Parapet Coping, Closed 2nd-Storey Slab & Roof Deck
    b.box((0.0, PARAPET_Y + 0.10, S - 0.18), (WX + 0.18, 0.20, 0.46), m["precast_dark"])
    b.box((0.0, PARAPET_Y + 0.10, ER_WALL_N + 0.18), (WX + 0.18, 0.20, 0.46), m["precast_dark"])
    for xf in (W + 0.18, E - 0.18):
        b.box((xf, PARAPET_Y + 0.10, (ER_WALL_N + S) / 2.0), (0.46, 0.20, S - ER_WALL_N - 0.72), m["precast_dark"])
    b.box((0.0, F2_Y, (ER_WALL_N + S) / 2.0), (WX - 2 * T, 0.30, S - ER_WALL_N - 2 * T), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.45, (ER_WALL_N + S) / 2.0), (WX - 2 * T, 0.28, S - ER_WALL_N - 2 * T), m["roof"], solid=True)

    # --- 4. Walkable Emergency Department Ground Floor: Waiting/Triage (East) & Trauma/Gurney Bays (West) ---
    # Central dividing wall between Walk-In Waiting/Triage (East) and Ambulance Trauma Corridor (West) at x = 0.0
    # with wide OPEN 2.80 m staff/patient doors at z = -12.0 and z = +8.0!
    b.wall("z", 0.0, ER_WALL_N + T, 14.00, F2_Y, m["plaster"],
           gaps=[(-12.00, 2.80, FLOOR_Y, FLOOR_Y + 2.55), (8.00, 2.80, FLOOR_Y, FLOOR_Y + 2.55)],
           thick=0.24, bottom=FLOOR_Y)
    # East Walk-In ER Waiting Room (x = +0.2..+24.6, z = -22.6..+14.0):
    #   Glass-shielded Triage Check-In Counter along x = +3.20 (z = -6.0 .. +2.0 -> wide 10 m clear entry from +8.00!)
    b.box((3.20, FLOOR_Y + 0.54, -2.00), (1.15, 1.08, 7.40), m["triage_blue"], solid=True)
    b.box((3.20, FLOOR_Y + 1.11, -2.00), (1.30, 0.06, 7.56), m["precast"])
    b.box((3.80, FLOOR_Y + 1.65, -2.00), (0.05, 1.02, 7.00), m["glass"])
    # Rows of wipeable ER waiting chairs along the bright East windows (x = +14.5 & +19.5)
    for wx in (14.50, 19.50):
        for wz in (-14.0, -9.0, -4.0, 1.0, 6.0):
            b.box((wx, FLOOR_Y + 0.42, wz), (0.76, 0.84, 2.80), m["triage_blue"], solid=True)

    # West Ambulance Gurney & Trauma Corridor (x = -24.6..-0.2, z = -22.6..+14.0):
    #   Clear 8+ m gurney entry straight in from -8.00 Ambulance Bay doors!
    #   2 Open-Front Trauma/Exam Bays tucked along the West wall (x = -24.5..-15.5) with privacy partitions, stretchers & carts
    for bz in (-14.0, -5.0, 4.0):
        b.box((-20.00, FLOOR_Y + 1.15, bz), (8.60, 2.30, 0.16), m["curtain"], solid=True)
    for sz in (-9.50, -0.50):
        b.box((-20.50, FLOOR_Y + 0.42, sz), (2.20, 0.84, 0.92), m["stretcher"], solid=True)
        b.box((-23.20, FLOOR_Y + 0.48, sz + 1.60), (0.80, 0.96, 1.25), m["steel"], solid=True)

    # Rear closed mechanical/imaging wing flanking South transfer corridor (z = +14..+30.6, 8.0 m central corridor clear!)
    for sgn in (-1, 1):
        b.wall("z", sgn * 4.20, 14.00, S - T, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
        b.wall("x", 14.00, sgn * 4.20 if sgn > 0 else W + T, E - T if sgn > 0 else sgn * 4.20, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)

    # Bright cool-white clinical lighting
    for lx in (-12.0, 0.0, 12.0):
        for lz in (-16.0, -5.0, 6.0, 22.0):
            if lz < 14.0 or lx == 0.0:
                b.box((lx, F2_Y - 0.18, lz), (2.80, 0.06, 1.20), m["lamp_cool"])

    notes = (
        "Oxgate Medical Campus Emergency Department (`oxgate_emergency`, exact 50.00 x 62.00 m "
        "`emergency` footprint from `tools/plan_oxgate_crossroads.py`; two storeys, parapet 9.40 m; "
        "level 4 cm gurney floor). Direct campus orientation (0 deg rotation): North (-Z) faces "
        "Station Street with an integrated 8.00 m deep drive-through ambulance canopy strictly "
        "within the 50 x 62 m footprint, red emergency fascia band, blank `sign_panel` (16.00 x "
        "1.05 m), and a 7.00 m wide x 4.40 m tall clear drive-through lane (verified with Borg 220: "
        "2.50 m overhead and >1.25 m/side door-exit margin). Two level North doors under the canopy: "
        "open 3.20 x 2.75 m Ambulance Gurney Bay (-8.00) and open 2.80 x 2.65 m Walk-In ER (+8.00), "
        "plus an open 2.60 x 2.55 m South campus exit (+Z). Walkable ground floor includes East ER "
        "Waiting/Triage and West Gurney Corridor with 2 open Trauma bays; 2nd storey is a closed "
        "shell. Station St faces -Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_emergency", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_emergency", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 4.5, 0.0)))


if __name__ == "__main__":
    build()
