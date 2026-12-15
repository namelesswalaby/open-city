"""Oxgate Municipal Arena / Fieldhouse (oxgate_arena) — #30 of the Oxgate pack.

88 x 76 m classic Midwest indoor arena and civic fieldhouse in warm red-brown brick
and Indiana limestone beneath a soaring barrel-vaulted standing-seam roof with
exposed steel arch ribs, clerestory daylighting, and arched lunette end windows.

Features:
- Street-facing South monumental limestone entrance pavilion with five wide open
  double-door entry bays (3.20 x 3.20 m each) beneath a projecting marquee canopy.
- Large framed blank name band (`sign_panel`, 44.0 x 2.8 m) directly over the
  front entrance doors for the game to paint the arena's name.
- Full wrap-around walkable concourse with ticket booths and concession counters,
  plus East and West side street entry portals.
- Three wide open 6.0 x 4.0 m portals leading directly from the concourse onto a
  grand, completely clear 60 x 45 m empty arena hall floor ringed by upper tiered
  spectator balconies and spanned overhead by exposed arched steel roof trusses.

Front faces +Z; zero on ground. Solid collider: `solid-colonly`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

# Exact footprint: 88.00 m wide (X) x 76.00 m deep (Z)
WX, DZ = 88.00, 76.00
W, E = -WX / 2, WX / 2            # -44.00 .. +44.00
N, S = -DZ / 2, DZ / 2            # -38.00 .. +38.00
S_WALL = 36.20                    # South recessed concourse facade; pavilion/canopy reaches +38.00
T = 0.60                          # Outer masonry wall thickness

# Vertical elevations (metres above y = 0.00 ground)
PLINTH_Y = 2.20
CONC_CEIL_Y = 5.40                # Walkable concourse ceiling height
BASE_TOP_Y = 11.60                # Main brick/limestone perimeter roof deck
PARAPET_Y = 12.40                 # Perimeter stone coping top
PAV_TOP_Y = 14.40                 # South monumental entrance pavilion crown
DRUM_TOP_Y = 15.00                # Clerestory drum / barrel-vault spring line
VAULT_CROWN_Y = 24.80             # Barrel-vault crown height
MONITOR_TOP_Y = 26.80             # Central roof skylight/vent monitor top

# Inner arena hall & barrel-vault span
HALL_W, HALL_E = -30.40, 30.40    # 60.8 m wide inner arena hall
HALL_N, HALL_S = -24.60, 21.40    # 46.0 m deep inner arena hall
VAULT_HALF_W = 34.00              # 68.0 m barrel-vault roof width (-34 .. +34)
VAULT_N, VAULT_S = -31.00, 31.00  # 62.0 m barrel-vault roof length

COLOURS = {
    "brick": "#8d4331",
    "brick_dark": "#6d3224",
    "limestone": "#cfc6b4",
    "limestone_light": "#dfd8c8",
    "limestone_dark": "#a69e8e",
    "roof": "#49545c",            # Weathered standing-seam zinc-slate barrel vault
    "roof_flat": "#35393e",       # Tar-and-gravel lower concourse flat roof
    "steel": "#2c333a",           # Structural steel arch ribs & roof trusses
    "bronze": "#3a3228",          # Entry door frames, mullions, marquee fascia
    "door": "#4d3e30",            # Swung-in arena lobby doors
    "glass": "#283946",           # Tall concourse & clerestory windows
    "skylight": "#6f8a98",        # Ridge monitor & lunette daylight glass
    "sign_panel": "#eee8da",      # Blank fascia band over doors for arena name
    "floor": "#c6c0b2",           # Terrazzo concourse floor
    "arena_floor": "#b7b2a6",     # Smooth empty arena concrete event floor
    "plaster": "#dad3c5",         # Concourse ceiling & inner hall wall plaster
    "counter": "#684e3b",         # Concession & box-office oak counters
    "brass": "#b69244",           # Ticket grilles & marquee trim
    "bowl_seat": "#563b36",       # Upper balcony bowl seating tiers
    "lamp_glow": "#f3e3b4",       # Warm marquee soffit & concourse lights
}


def _arch_profile(half_w, y_spring, y_crown, steps=5):
    """Return list of (y_up, full_width) pairs from spring line to flat crown strip."""
    pts = []
    rise = y_crown - y_spring
    for i in range(steps + 1):
        # Stop slightly before 90 deg so the crown has a crisp 8.4 m ridge deck for the monitor
        ang = (math.pi * 0.46) * (i / steps)
        y = y_spring + rise * math.sin(ang)
        w = 2.0 * half_w * math.cos(ang)
        pts.append((y, w))
    return pts


def _add_vault_prism(part, z0, z1, y0, w0, y1, w1, mat_side, mat_end=None, mat_top=None, mat_bot=None):
    """Add one horizontal tapered prism slice of a Z-running barrel vault to an oc_build.Part."""
    cy = -(z0 + z1) / 2.0         # Game Z -> Blender -Y
    d = abs(z1 - z0)
    faces = {
        "left": mat_side,
        "right": mat_side,
        "front": mat_end or mat_side,
        "back": mat_end or mat_side,
        "top": mat_top or mat_side,
        "bottom": mat_bot or mat_side,
    }
    part.prism((0.0, cy, y0, w0, d), (0.0, cy, y1, w1, d), mat_side, faces=faces)


def _concourse_win_x(b, m, x, z_face, sgn, y0=5.40, y1=9.80, w=3.60):
    """Tall multi-pane concourse window on a South/North wall."""
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.08), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.16))
    b.box((x, y0 - 0.12, z_face + sgn * 0.09), (w + 0.36, 0.24, 0.22), m["limestone_light"])
    b.box((x, y1 + 0.14, z_face + sgn * 0.09), (w + 0.42, 0.28, 0.22), m["limestone_light"])
    for mx in (-w * 0.28, 0.0, w * 0.28):
        b.box((x + mx, yc, z_face - sgn * 0.08), (0.07, h, 0.08), m["bronze"])
    for frac in (0.33, 0.67):
        b.box((x, y0 + h * frac, z_face - sgn * 0.08), (w, 0.08, 0.08), m["bronze"])


def _concourse_win_z(b, m, z, x_face, sgn, y0=5.40, y1=9.80, w=3.80):
    """Tall multi-pane concourse window on an East/West wall."""
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face - sgn * (T / 2.0), yc, z), (0.08, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2.0), yc, z), (0.16, h, w))
    b.box((x_face + sgn * 0.09, y0 - 0.12, z), (0.22, 0.24, w + 0.36), m["limestone_light"])
    b.box((x_face + sgn * 0.09, y1 + 0.14, z), (0.22, 0.28, w + 0.42), m["limestone_light"])
    for mz in (-w * 0.28, 0.0, w * 0.28):
        b.box((x_face - sgn * 0.08, yc, z + mz), (0.08, h, 0.07), m["bronze"])
    for frac in (0.33, 0.67):
        b.box((x_face - sgn * 0.08, y0 + h * frac, z), (0.08, 0.08, w), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "lamp_glow", "steel")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_arena")
    b.first = m["brick"]

    # --- 1. Ground Foundation, Walkable Concourse Floor & Empty Arena Hall Floor ---
    # Solid ground base slab (-0.50 .. 0.00) spanning full 88 x 76 m footprint
    b.box((0.0, -0.25, 0.0), (WX, 0.50, DZ), m["limestone_dark"], solid=True)
    # Concourse terrazzo floor finish (+0.014 m clear of base slab -> zero z-fighting)
    b.box((0.0, 0.014, (N + S_WALL) / 2.0), (WX - 1.20, 0.028, S_WALL - N - 1.20), m["floor"])
    # Outer South entrance sidewalk apron (+36.2 .. +38.0)
    b.box((0.0, 0.014, (S_WALL + S) / 2.0), (WX, 0.028, S - S_WALL), m["limestone"])
    # Empty indoor arena event floor inside the inner bowl (+0.032 m clear above terrazzo)
    b.box((0.0, 0.022, (HALL_N + HALL_S) / 2.0),
          (HALL_E - HALL_W - 0.80, 0.044, HALL_S - HALL_N - 0.80), m["arena_floor"])

    # --- 2. Outer Concourse Perimeter Walls (y = 0.00 .. 11.60 m) ---
    # 2a. South Street Wall (z = +36.20): 5 wide open entrance doors + flanking tall windows
    s_door_xs = (-16.0, -8.0, 0.0, 8.0, 16.0)
    s_win_xs = (-38.0, -31.0, 31.0, 38.0)
    s_gaps = ([(x, 3.20, 0.0, 3.30) for x in s_door_xs]
              + [(x, 3.60, 5.40, 9.80) for x in s_win_xs])
    b.wall("x", S_WALL - T / 2.0, W, E, BASE_TOP_Y, m["brick"], gaps=s_gaps, thick=T)
    for ux in s_win_xs:
        _concourse_win_x(b, m, ux, S_WALL, 1)
    # Swung-in dark bronze/wood double doors on each of the 5 open entrances
    for dx in s_door_xs:
        b.box((dx, 3.40, S_WALL - 0.12), (3.50, 0.24, 0.36), m["bronze"], solid=True)
        for sgn in (-1, 1):
            b.box((dx + sgn * 1.54, 1.62, S_WALL - T - 0.72), (0.08, 3.20, 1.38), m["door"])

    # 2b. North Rear Wall (z = -38.00): 2 loading dock doors + 2 service exits + upper windows
    n_win_xs = (-38.0, -30.0, -22.0, -14.0, -6.0, 6.0, 14.0, 22.0, 30.0, 38.0)
    b.wall("x", N + T / 2.0, W, E, BASE_TOP_Y, m["brick"],
           gaps=[(x, 3.60, 5.40, 9.80) for x in n_win_xs], thick=T)
    for ux in n_win_xs:
        _concourse_win_x(b, m, ux, N, -1)
    # Two closed steel event/truck roll-up loading doors & rear service double doors (centered in bays!)
    for lx in (-6.0, 6.0):
        b.box((lx, 2.25, N - 0.12), (4.80, 4.50, 0.24), m["steel"])
        b.box((lx, 4.66, N - 0.16), (5.30, 0.30, 0.32), m["limestone_light"])
        for ry in (0.9, 1.8, 2.7, 3.6):
            b.box((lx, ry, N - 0.25), (4.60, 0.06, 0.04), m["bronze"])
    for sx in (-22.0, 22.0):
        b.box((sx, 1.45, N - 0.10), (2.20, 2.90, 0.20), m["door"])
        b.box((sx, 3.04, N - 0.14), (2.60, 0.24, 0.26), m["limestone_light"])

    # 2c. West (-44.00) & East (+44.00) Side Walls: side street open entry at z = +26 + 9 upper windows
    ew_win_zs = (-32.0, -24.0, -16.0, -8.0, 0.0, 8.0, 16.0, 24.0, 31.0)
    for sgn, xf in ((-1, W), (1, E)):
        ew_gaps = [(26.0, 2.80, 0.0, 3.10)] + [(z, 3.80, 5.40, 9.80) for z in ew_win_zs]
        b.wall("z", xf - sgn * (T / 2.0), N, S_WALL, BASE_TOP_Y, m["brick"], gaps=ew_gaps, thick=T)
        for uz in ew_win_zs:
            _concourse_win_z(b, m, uz, xf, sgn)
        # Side street open entry surround & swung-in doors
        b.box((xf + sgn * 0.12, 3.25, 26.0), (0.36, 0.30, 3.40), m["limestone_light"], solid=True)
        b.box((xf + sgn * 0.32, 3.55, 26.0), (0.64, 0.26, 4.00), m["bronze"], solid=True)
        for ds in (-1, 1):
            b.box((xf - sgn * (T + 0.65), 1.52, 26.0 + ds * 1.34), (1.26, 3.00, 0.08), m["door"])

    # --- 3. Rusticated Limestone Base Plinth, Belt Courses, Vertical Pilasters & Parapet Coping ---
    # Limestone water-table belt course at y = 2.20 & main cornice at y = 11.40
    # South wing plinth strips (left & right of the 50 m entrance pavilion)
    for sx in (-35.0, 35.0):
        b.box((sx, PLINTH_Y / 2.0, S_WALL + 0.08), (18.20, PLINTH_Y, 0.20), m["limestone_dark"])
        b.box((sx, PLINTH_Y + 0.12, S_WALL + 0.12), (18.40, 0.24, 0.28), m["limestone_light"])
    # North plinth & belt (cleanly split around loading dock doors at ±6 and service doors at ±22!)
    for x0, x1 in ((-44.10, -23.30), (-20.70, -8.65), (-3.35, 3.35), (8.65, 20.70), (23.30, 44.10)):
        b.box(((x0 + x1) / 2.0, PLINTH_Y / 2.0, N - 0.08), (x1 - x0, PLINTH_Y, 0.20), m["limestone_dark"])
        b.box(((x0 + x1) / 2.0, PLINTH_Y + 0.12, N - 0.12), (x1 - x0, 0.24, 0.28), m["limestone_light"])
    # West & East plinth & belt (split around z = +26.0 side entry)
    for sgn, xf in ((-1, W), (1, E)):
        for z0, z1 in ((N, 24.40), (27.60, S_WALL)):
            b.box((xf + sgn * 0.08, PLINTH_Y / 2.0, (z0 + z1) / 2.0), (0.20, PLINTH_Y, z1 - z0), m["limestone_dark"])
            b.box((xf + sgn * 0.12, PLINTH_Y + 0.12, (z0 + z1) / 2.0), (0.28, 0.24, z1 - z0), m["limestone_light"])

    # Vertical limestone pilasters along North, East, West, and South wings
    for px in (-43.5, -34.0, -26.0, -18.0, -10.0, -2.0, 2.0, 10.0, 18.0, 26.0, 34.0, 43.5):
        b.box((px, 6.80, N - 0.14), (0.85, 9.20, 0.30), m["limestone"])
    for px in (-43.5, -34.5, 34.5, 43.5):
        b.box((px, 6.80, S_WALL + 0.14), (0.85, 9.20, 0.30), m["limestone"])
    for sgn, xf in ((-1, W), (1, E)):
        for pz in (-37.5, -28.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0, 35.7):
            b.box((xf + sgn * 0.14, 6.80, pz), (0.30, 9.20, 0.85), m["limestone"])

    # Perimeter flat roof deck (y = 11.40 .. 11.65) + 4 perimeter stone parapet walls & coping
    b.box((0.0, BASE_TOP_Y - 0.10, (N + S_WALL) / 2.0), (WX - 0.80, 0.30, S_WALL - N - 0.80), m["roof_flat"], solid=True)
    # 4 perimeter parapet walls (keeps roof_flat cleanly visible inside parapets!)
    for z_p in (N + 0.32, S_WALL - 0.32):
        b.box((0.0, (BASE_TOP_Y + PARAPET_Y) / 2.0, z_p), (WX + 0.10, PARAPET_Y - BASE_TOP_Y, 0.64), m["brick"])
        b.box((0.0, PARAPET_Y + 0.12, z_p), (WX + 0.46, 0.24, 0.86), m["limestone_light"])
    for x_p in (W + 0.32, E - 0.32):
        b.box((x_p, (BASE_TOP_Y + PARAPET_Y) / 2.0, (N + S_WALL) / 2.0), (0.64, PARAPET_Y - BASE_TOP_Y, S_WALL - N), m["brick"])
        b.box((x_p, PARAPET_Y + 0.12, (N + S_WALL) / 2.0), (0.86, 0.24, S_WALL - N + 0.46), m["limestone_light"])

    # --- 4. Monumental South Limestone Entrance Pavilion, Canopy & Blank Name Band (`sign_panel`) ---
    # Flanking pavilion limestone pylons (x = -26.0 .. -21.0 and +21.0 .. +26.0)
    for sx in (-1, 1):
        b.box((sx * 23.60, PAV_TOP_Y / 2.0, 36.85), (4.80, PAV_TOP_Y, 1.90), m["limestone"], solid=True)
        b.box((sx * 23.60, PAV_TOP_Y + 0.22, 36.90), (5.20, 0.44, 2.20), m["limestone_light"])
        # Vertical Art-Deco fluted limestone ribs on each pylon
        for rx in (-1.4, 0.0, 1.4):
            b.box((sx * 23.60 + rx, 7.60, 37.86), (0.42, 12.20, 0.22), m["limestone_light"])

    # Six fluted limestone entrance piers between the 5 wide open doors (z = +36.2 .. +37.6)
    for px in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0):
        b.box((px, 2.20, 36.90), (1.30, 4.40, 1.40), m["limestone"], solid=True)
        b.box((px, 0.35, 36.90), (1.50, 0.70, 1.60), m["limestone_dark"])

    # Projecting Entrance Marquee Canopy over the 5 doors (x = -22.2 .. +22.2, z = +36.2 .. +38.0, y = 4.35 .. 5.15)
    b.box((0.0, 4.75, 37.10), (44.40, 0.80, 1.80), m["bronze"], solid=True)
    b.box((0.0, 5.18, 37.10), (44.80, 0.16, 1.96), m["brass"])
    b.box((0.0, 4.36, 37.10), (44.60, 0.12, 1.90), m["brass"])
    # Warm soffit light strips under the canopy over each entry door
    for dx in s_door_xs:
        b.box((dx, 4.30, 37.10), (3.00, 0.06, 0.80), m["lamp_glow"])

    # Upper Entrance Pavilion Spandrel Wall (y = 5.15 .. 14.40, z = +36.2 .. +37.5)
    b.box((0.0, 9.80, 36.85), (42.80, 9.25, 1.30), m["limestone"], solid=True)
    b.box((0.0, PAV_TOP_Y + 0.22, 36.90), (43.40, 0.44, 1.70), m["limestone_light"])

    # PROMINENT BLANK NAME BAND (`sign_panel`): 44.0 m wide x 2.60 m tall directly over the doors!
    b.box((0.0, 7.15, 37.58), (43.20, 2.60, 0.22), m["sign_panel"])
    # Crisp limestone cornice frame around the blank name band
    b.box((0.0, 8.56, 37.66), (44.00, 0.26, 0.34), m["limestone_light"])
    b.box((0.0, 5.74, 37.66), (44.00, 0.26, 0.34), m["limestone_light"])
    for sx in (-21.80, 21.80):
        b.box((sx, 7.15, 37.66), (0.36, 3.06, 0.34), m["limestone_light"])

    # Upper Pavilion Daylight Clerestory Windows above the blank name band (y = 9.3 .. 13.4 m)
    for wx in (-16.0, -8.0, 0.0, 8.0, 16.0):
        b.box((wx, 11.35, 37.54), (5.20, 3.80, 0.14), m["glass"])
        for mx in (-1.7, 0.0, 1.7):
            b.box((wx + mx, 11.35, 37.62), (0.12, 3.80, 0.12), m["bronze"])
        b.box((wx, 11.35, 37.62), (5.20, 0.12, 0.12), m["bronze"])
        b.box((wx, 9.35, 37.64), (5.60, 0.22, 0.26), m["limestone_light"])

    # --- 5. Soaring Recessed Clerestory Drum & Barrel-Vaulted Fieldhouse Roof (y = 11.6 .. 26.8 m) ---
    # Clerestory drum walls (x = -34 .. +34, z = -31 .. +31, y = 11.6 .. 15.0 m)
    b.box((0.0, 13.30, VAULT_S - 0.35), (68.00, 3.40, 0.70), m["brick"], solid=True)
    b.box((0.0, 13.30, VAULT_N + 0.35), (68.00, 3.40, 0.70), m["brick"], solid=True)
    for sx in (-1, 1):
        b.box((sx * (VAULT_HALF_W - 0.35), 13.30, 0.0), (0.70, 3.40, VAULT_S - VAULT_N), m["brick"], solid=True)
        # Continuous East & West clerestory daylight ribbon windows (y = 12.4 .. 14.5 m)
        for cz in (-24.0, -16.0, -8.0, 0.0, 8.0, 16.0, 24.0):
            b.box((sx * (VAULT_HALF_W + 0.04), 13.45, cz), (0.12, 2.10, 6.40), m["skylight"])
            for mz in (-2.1, 0.0, 2.1):
                b.box((sx * (VAULT_HALF_W + 0.10), 13.45, cz + mz), (0.10, 2.10, 0.10), m["steel"])
        # Clerestory limestone eave cornice at spring line (y = 14.90 m)
        b.box((sx * (VAULT_HALF_W + 0.30), DRUM_TOP_Y - 0.12, 0.0), (1.00, 0.36, VAULT_S - VAULT_N + 0.80), m["limestone_light"])

    # 5-tier Barrel-Vaulted Standing-Seam Metal Roof (y = 15.0 .. 24.8 m)
    profile = _arch_profile(VAULT_HALF_W, DRUM_TOP_Y, VAULT_CROWN_Y, steps=5)
    for i in range(len(profile) - 1):
        y0, w0 = profile[i]
        y1, w1 = profile[i + 1]
        _add_vault_prism(b.seen, VAULT_N, VAULT_S, y0, w0, y1, w1,
                         mat_side=m["roof"], mat_end=m["limestone"],
                         mat_top=m["roof"], mat_bot=m["plaster"])
        _add_vault_prism(b.solid, VAULT_N, VAULT_S, y0, w0, y1, w1, mat_side=m["brick"])

    # Proud exposed dark-steel exterior arch ribs every 8.0 m along Z!
    rib_profile = _arch_profile(VAULT_HALF_W + 0.24, DRUM_TOP_Y, VAULT_CROWN_Y + 0.22, steps=5)
    for rz in (-28.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0):
        for i in range(len(rib_profile) - 1):
            y0, w0 = rib_profile[i]
            y1, w1 = rib_profile[i + 1]
            _add_vault_prism(b.seen, rz - 0.24, rz + 0.24, y0, w0, y1, w1,
                             mat_side=m["steel"], mat_end=m["steel"], mat_top=m["steel"])

    # Grand Arched Lunette Fieldhouse Windows on both South (+31.0) and North (-31.0) Vault Ends!
    rim_profile = _arch_profile(VAULT_HALF_W + 0.20, DRUM_TOP_Y, VAULT_CROWN_Y + 0.18, steps=5)
    for z_end, sgn in ((VAULT_S, 1), (VAULT_N, -1)):
        # Limestone end-arch coping rim framing the gable lunette
        for i in range(len(rim_profile) - 1):
            y0, w0 = rim_profile[i]
            y1, w1 = rim_profile[i + 1]
            _add_vault_prism(b.seen, z_end - 0.10, z_end + sgn * 0.45,
                             y0, w0, y1, w1,
                             mat_side=m["limestone_light"], mat_end=m["limestone"], mat_top=m["limestone_light"])
        # Stepped arched daylight glass infill across the broad central lunette (tiers 0..3)
        lunette_bands = (
            (15.30, 17.80, 48.00),
            (17.80, 20.30, 38.00),
            (20.30, 22.40, 24.00),
        )
        for ly0, ly1, lw in lunette_bands:
            b.box((0.0, (ly0 + ly1) / 2.0, z_end + sgn * 0.48), (lw, ly1 - ly0, 0.14), m["skylight"])
            b.box((0.0, ly0, z_end + sgn * 0.56), (lw + 0.40, 0.18, 0.14), m["steel"])
        # Vertical bronze/steel mullions spanning the lunette height
        for mx in (-20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 20.0):
            mh = 6.90 if abs(mx) <= 10.0 else (4.90 if abs(mx) <= 17.0 else 2.50)
            b.box((mx, 15.30 + mh / 2.0, z_end + sgn * 0.56), (0.18, mh, 0.14), m["steel"])

    # Central Raised Skylight / Ventilation Ridge Monitor running along the barrel crown (y = 24.7 .. 26.8 m)
    b.box((0.0, 25.45, 0.0), (8.20, 1.70, 56.00), m["steel"], solid=True)
    for sx in (-1, 1):
        for mz in (-22.0, -11.0, 0.0, 11.0, 22.0):
            b.box((sx * 4.14, 25.50, mz), (0.10, 1.10, 9.20), m["skylight"])
    # Pitched standing-seam monitor cap
    _add_vault_prism(b.seen, -28.40, 28.40, 26.25, 9.20, MONITOR_TOP_Y, 0.40,
                     mat_side=m["roof"], mat_end=m["steel"], mat_top=m["steel"])

    # --- 6. Walkable Concourse Interior, Box Offices, Concessions & Open Portals into Empty Arena Hall ---
    # Concourse ceiling ring (y = 5.40 m) cleanly inset inside outer brick walls (zero wall bleed!)
    b.box((0.0, CONC_CEIL_Y, (HALL_S + (S_WALL - T)) / 2.0), (WX - 2 * T, 0.24, (S_WALL - T) - HALL_S), m["plaster"])
    b.box((0.0, CONC_CEIL_Y, ((N + T) + HALL_N) / 2.0), (WX - 2 * T, 0.24, HALL_N - (N + T)), m["plaster"])
    for sx, x0, x1 in ((-1, W + T, HALL_W), (1, HALL_E, E - T)):
        b.box(((x0 + x1) / 2.0, CONC_CEIL_Y, (HALL_N + HALL_S) / 2.0),
              (x1 - x0, 0.24, HALL_S - HALL_N), m["plaster"])

    # Inner Arena Bowl Perimeter Partition Walls (y = 0.0 .. 5.4 m) with THREE GRAND 6.0 x 4.0 m OPEN PORTALS!
    # South inner bowl wall (z = HALL_S = +21.40): wide 6.40 m center portal + two 4.40 m side portals
    b.wall("x", HALL_S, HALL_W, HALL_E, CONC_CEIL_Y, m["plaster"],
           gaps=[(-18.0, 4.40, 0.0, 4.00), (0.0, 6.40, 0.0, 4.20), (18.0, 4.40, 0.0, 4.00)], thick=0.50)
    # North inner bowl wall (z = HALL_N = -24.60): wide 6.0 m backstage / event portal
    b.wall("x", HALL_N, HALL_W, HALL_E, CONC_CEIL_Y, m["plaster"],
           gaps=[(0.0, 6.00, 0.0, 4.20)], thick=0.50)
    # West & East inner bowl walls (x = ±30.40): wide 6.0 m center-court concourse portals at z = -1.60
    for xw in (HALL_W, HALL_E):
        b.wall("z", xw, HALL_N, HALL_S, CONC_CEIL_Y, m["plaster"],
               gaps=[(-1.60, 6.00, 0.0, 4.20)], thick=0.50)

    # Upper Tiered Spectator Balcony Bowl framing the empty arena hall overhead (y = 5.4 .. 11.4 m)
    # Completely clear of the walkable ground floor!
    for tier in range(4):
        ty = 5.80 + tier * 1.35
        inset = tier * 1.45
        # South & North balcony tiers
        b.box((0.0, ty, HALL_S + 1.10 + inset), (HALL_E - HALL_W + 2.0, 0.90, 1.60), m["bowl_seat"])
        b.box((0.0, ty, HALL_N - 1.10 - inset), (HALL_E - HALL_W + 2.0, 0.90, 1.60), m["bowl_seat"])
        # West & East balcony tiers
        b.box((HALL_W - 1.10 - inset, ty, (HALL_N + HALL_S) / 2.0), (1.60, 0.90, HALL_S - HALL_N), m["bowl_seat"])
        b.box((HALL_E + 1.10 + inset, ty, (HALL_N + HALL_S) / 2.0), (1.60, 0.90, HALL_S - HALL_N), m["bowl_seat"])
    # Balcony front safety fascia parapet around the upper bowl edge
    b.box((0.0, 6.10, HALL_S + 0.15), (HALL_E - HALL_W, 1.10, 0.24), m["limestone"])
    b.box((0.0, 6.10, HALL_N - 0.15), (HALL_E - HALL_W, 1.10, 0.24), m["limestone"])
    b.box((HALL_W - 0.15, 6.10, (HALL_N + HALL_S) / 2.0), (0.24, 1.10, HALL_S - HALL_N), m["limestone"])
    b.box((HALL_E + 0.15, 6.10, (HALL_N + HALL_S) / 2.0), (0.24, 1.10, HALL_S - HALL_N), m["limestone"])

    # South Concourse Furnishings: Flanking Box Office Booths & Concession Counters (leaving broad walkways!)
    for bx in (-29.50, 29.50):
        # Ticket / Box Office kiosk tucked near the corners of the South lobby
        b.box((bx, 0.55, 31.20), (6.40, 1.10, 2.20), m["counter"], solid=True)
        b.box((bx, 1.12, 31.20), (6.60, 0.10, 2.40), m["limestone_light"])
        b.box((bx, 2.15, 31.20), (5.80, 1.40, 0.12), m["glass"])
        for gx in (-1.8, 0.0, 1.8):
            b.box((bx + gx, 1.70, 32.30), (0.70, 0.90, 0.08), m["brass"])
    # Two Concession Counters against the South inner bowl wall (between the open portals!)
    for cx in (-9.0, 9.0):
        b.box((cx, 0.55, HALL_S + 1.40), (7.60, 1.10, 1.80), m["counter"], solid=True)
        b.box((cx, 1.12, HALL_S + 1.40), (7.80, 0.10, 2.00), m["limestone_light"])
        b.box((cx, 3.60, HALL_S + 0.45), (7.40, 0.80, 0.18), m["sign_panel"])

    # Warm concourse ceiling light panels & structural lobby columns
    for lx in (-24.0, -12.0, 0.0, 12.0, 24.0):
        b.box((lx, CONC_CEIL_Y - 0.14, 28.80), (4.00, 0.08, 0.80), m["lamp_glow"])
    for cx in (-22.0, -12.0, 12.0, 22.0):
        b.box((cx, CONC_CEIL_Y / 2.0, 28.80), (0.70, CONC_CEIL_Y, 0.70), m["limestone"], solid=True)

    # Interior Exposed Steel Roof Trusses high over the empty arena hall (y = 14.8 .. 15.6 m)
    for tz in (-20.0, -10.0, 0.0, 10.0, 20.0):
        b.box((0.0, 15.20, tz), (64.00, 0.45, 0.35), m["steel"])
        b.box((0.0, 17.60, tz), (56.00, 0.35, 0.30), m["steel"])
        for tx in (-24.0, -16.0, -8.0, 0.0, 8.0, 16.0, 24.0):
            b.box((tx, 16.40, tz), (0.28, 2.40, 0.28), m["steel"])

    notes = (
        "Oxgate Municipal Arena / Fieldhouse (exact 88.00 x 76.00 m footprint; perimeter "
        "parapet 12.40 m, South entrance pavilion 14.40 m, barrel-vaulted steel-ribbed roof "
        "24.80 m, skylight ridge monitor 26.80 m). Classic Midwest red-brick and Indiana-limestone "
        "indoor arena with five wide open 3.20 x 3.30 m front entry doors beneath a projecting "
        "canopy, a prominent 43.2 x 2.6 m blank fascia band (`sign_panel`) over the doors for "
        "a name, East/West side street entries, a full walkable wrap-around concourse with box "
        "offices and concession counters, and wide 6.0 x 4.2 m open portals leading straight onto "
        "a completely clear 60 x 45 m empty indoor arena floor ringed by upper spectator balconies "
        "and exposed steel fieldhouse trusses. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_arena", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_arena", record["size_m"],
               shots=(("front", 32, 20), ("back", 212, 20)),
               middle=bl((0.0, 12.0, 0.0)))


if __name__ == "__main__":
    build()
