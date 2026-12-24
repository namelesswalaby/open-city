"""Oxgate Landmark: Downtown Movie Palace (32.00 x 35.00 m, four storeys), with a projecting
blank Art Deco marquee over the pavement, freestanding ticket booth, and walkable grand lobby.

Run with:  python3 art/build.py oxgate_movie_palace
Writes mods/base/models/oxgate_movie_palace.glb and art/data/oxgate_movie_palace.json.

A 1920s/1930s Midwest Art Deco movie palace anchoring downtown's entertainment block:
  * Footprint: 32.00 m wide along X (-16.00 .. +16.00) by 35.00 m deep along Z (-17.50 .. +17.50),
    plus a cantilevered trapezoidal Art Deco marquee projecting 3.60 m over the Main Street
    pavement (underside 3.55 m high, supported by steel tie-rods so the sidewalk is unobstructed).
  * Cream glazed Art Deco terracotta front facade (four storeys, parapet 16.20 m, stepped central
    crown 18.60 m) accented with teal-enamel spandrels and gold chevrons, paired with a dark-red
    brick auditorium box (15.80 m) and tall rear stage fly-tower (22.60 m).
  * Marquee & vertical blade fin: three large BLANK cream-white backlit marquee panels (front and
    two angled sides) plus a tall blank vertical blade fin above the marquee for the game's lettering.
  * Recessed terrazzo ticket vestibule with a freestanding brass-and-glass ticket booth flanked by
    two wide open walk-in lobby doorways (2.40 x 2.60 m each, swung-in `door` leaves inside).
  * Walkable crimson-carpeted Art Deco grand lobby with central concession/popcorn counter, poster
    display cases, flanking balcony stairways, and shut auditorium double doors.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Main Street front faces +Z).
Zero on ground at the centre of the 32.00 x 35.00 m building footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "terracotta": "#e0d7c4",
    "terracotta_light": "#eee7d8",
    "terracotta_dark": "#bfb49f",
    "brick": "#823c31",
    "brick_dark": "#612c24",
    "crimson": "#781f27",
    "teal": "#245459",
    "brass": "#d4a846",
    "bronze": "#3d3328",
    "sign_panel": "#f4efe2",
    "glass": "#22333e",
    "poster": "#3a4c5e",
    "terrazzo": "#d5cec0",
    "carpet": "#7e1e26",
    "carpet_gold": "#c89b3c",
    "plaster": "#ebe4d6",
    "door": "#641c23",
    "roof": "#3d4145",
    "concrete": "#8f8d85",
    "steel": "#454a4f",
    "lantern": "#f0c870",
    "dark": "#1b1d1f",
}

WX, WZ = 32.00, 35.00
W, E = -WX / 2, WX / 2             # -16.00 .. +16.00
N, S = -WZ / 2, WZ / 2             # -17.50 .. +17.50
T = 0.44

FLOOR_Y = 0.08
LOBBY_CEIL_Y = 6.80
LOBBY_BACK_Z = 5.40                # Back wall of walkable lobby (z = +5.40 .. +13.40)
VES_Z = 13.40                      # Recessed lobby entrance wall
FACADE_TOP_Y = 16.20
AUD_TOP_Y = 15.60
FLY_TOP_Y = 22.60


def build():
    oc.reset()
    shiny = ("glass", "brass", "lantern", "terrazzo")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.86) for role, c in COLOURS.items()}
    b = Build("oxgate_movie_palace")
    b.first = m["terracotta"]

    # --- Concrete foundation slab (-0.45 .. +0.08 m) & Lobby Floor (terrazzo vestibule + crimson carpet) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Recessed terrazzo ticket vestibule floor (x = -7.6 .. +7.6, z = 13.4 .. 17.5)
    b.box((0.0, FLOOR_Y + 0.010, 15.45), (15.20, 0.020, 4.10), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.024, 15.45), (9.60, 0.014, 2.80), m["crimson"])
    b.box((0.0, FLOOR_Y + 0.034, 15.45), (8.60, 0.014, 2.10), m["terrazzo"])
    # Walkable grand lobby plush crimson carpet with gold border inlay
    b.box((0.0, FLOOR_Y + 0.010, (LOBBY_BACK_Z + VES_Z) / 2), (WX - 2 * T, 0.020, VES_Z - LOBBY_BACK_Z), m["carpet"])
    b.box((0.0, FLOOR_Y + 0.024, (LOBBY_BACK_Z + VES_Z) / 2), (24.00, 0.014, 6.00), m["carpet_gold"])
    b.box((0.0, FLOOR_Y + 0.034, (LOBBY_BACK_Z + VES_Z) / 2), (23.00, 0.014, 5.20), m["carpet"])

    # --- Rear Brick Auditorium Box (z = -17.50 .. +5.40) & Tall Stage Fly-Tower ---
    # Auditorium solid mass (behind the walkable lobby; z = -17.50 .. +5.40, y = 0.08 .. 15.60)
    aud_d = LOBBY_BACK_Z - N       # 22.90 m
    b.box((0.0, (FLOOR_Y + AUD_TOP_Y) / 2, (N + LOBBY_BACK_Z) / 2), (WX, AUD_TOP_Y - FLOOR_Y, aud_d), m["brick"], solid=True)
    b.box((0.0, AUD_TOP_Y + 0.13, (N + LOBBY_BACK_Z) / 2), (WX - 0.80, 0.26, aud_d - 0.80), m["roof"], solid=True)
    # Brick side-wall pilasters & fire exit doors along East and West auditorium walls
    for sgn, xf in ((-1, W), (1, E)):
        for pz in (-15.0, -10.5, -6.0, -1.5, 3.0):
            b.box((xf + sgn * 0.08, (FLOOR_Y + AUD_TOP_Y) / 2, pz), (0.24, AUD_TOP_Y - FLOOR_Y, 0.90), m["brick_dark"])
        # Shut steel auditorium fire exit doors
        for ez in (-8.25, 0.75):
            b.box((xf + sgn * 0.04, FLOOR_Y + 1.25, ez), (0.12, 2.50, 1.90), m["steel"])
            b.box((xf + sgn * 0.08, FLOOR_Y + 2.60, ez), (0.22, 0.20, 2.16), m["terracotta_dark"])
    # Rear alley stage loading doors & coping (-Z = -17.50)
    b.box((0.0, FLOOR_Y + 1.75, N - 0.04), (3.40, 3.50, 0.14), m["steel"])
    b.box((0.0, FLOOR_Y + 3.62, N - 0.08), (3.80, 0.24, 0.24), m["terracotta_dark"])
    b.box((0.0, AUD_TOP_Y + 0.12, N + 0.24), (WX + 0.16, 0.24, 0.56), m["terracotta_dark"], solid=True)
    # Tall Stage Fly-Tower rising above rear of auditorium (x = -10.8 .. +10.8, z = -17.3 .. -11.3, y = 15.6 .. 22.6)
    b.box((0.0, (AUD_TOP_Y + FLY_TOP_Y) / 2, -14.30), (21.60, FLY_TOP_Y - AUD_TOP_Y, 6.00), m["brick_dark"], solid=True)
    b.box((0.0, FLY_TOP_Y + 0.14, -14.30), (22.00, 0.28, 6.40), m["terracotta_dark"], solid=True)
    b.box((0.0, FLY_TOP_Y + 0.20, -14.30), (20.80, 0.14, 5.20), m["roof"])
    for lx in (-6.0, 0.0, 6.0):
        b.box((lx, 19.60, -17.34), (2.20, 2.00, 0.14), m["steel"])
        b.box((lx, 19.60, -11.26), (2.20, 2.00, 0.14), m["steel"])

    # --- Front Four-Storey Terracotta Lobby Block (z = +5.40 .. +17.50, y = 0.08 .. 16.20 m) ---
    # Side walls of lobby block (z = +5.40 .. +17.50), rising 0.45 m above roof as clean parapet
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * (T / 2), (FLOOR_Y + FACADE_TOP_Y + 0.45) / 2, (LOBBY_BACK_Z + S) / 2),
              (T, FACADE_TOP_Y + 0.45 - FLOOR_Y, S - LOBBY_BACK_Z), m["terracotta"], solid=True)
        b.box((xf - sgn * (T / 2), FACADE_TOP_Y + 0.50, (LOBBY_BACK_Z + S) / 2),
              (T + 0.14, 0.14, S - LOBBY_BACK_Z + 0.10), m["terracotta_light"], solid=True)
        # Side upper windows on lobby block (floors 2-4)
        for wy in (7.80, 11.40):
            for wz in (8.60, 12.80):
                b.box((xf + sgn * 0.02, wy, wz), (0.08, 2.20, 1.60), m["glass"])
                b.box((xf + sgn * 0.06, wy - 1.18, wz), (0.16, 0.14, 1.80), m["terracotta_light"])
    # Lobby ceiling slab & upper floors closed mass (y = 6.80 .. 16.20, z = +5.40 .. +17.10)
    b.box((0.0, LOBBY_CEIL_Y, (LOBBY_BACK_Z + S) / 2), (WX - 2 * T, 0.36, S - LOBBY_BACK_Z), m["plaster"], solid=True)
    b.box((0.0, (LOBBY_CEIL_Y + 0.18 + FACADE_TOP_Y) / 2, (LOBBY_BACK_Z + S - 0.50) / 2),
          (WX - 0.88, FACADE_TOP_Y - LOBBY_CEIL_Y - 0.18, S - LOBBY_BACK_Z - 0.50), m["terracotta"], solid=True)
    b.box((0.0, FACADE_TOP_Y + 0.10, (LOBBY_BACK_Z + S - 0.40) / 2), (WX - 0.90, 0.20, S - LOBBY_BACK_Z - 0.60), m["roof"], solid=True)

    # --- Ground Floor Main Street Facade (+Z = +17.50): Flanking Poster Wings + Open Ticket Vestibule ---
    # West (-16.0 .. -7.6) & East (+7.6 .. +16.0) ground-floor terracotta wings with brass poster cases
    for sgn in (-1, 1):
        wx_mid = sgn * 11.80
        b.box((wx_mid, (FLOOR_Y + 5.60) / 2, S - T / 2), (8.40, 5.60 - FLOOR_Y, T), m["terracotta"], solid=True)
        # Deep crimson granite base plinth under wings
        b.box((wx_mid, 0.48, S + 0.04), (8.40, 0.80, 0.14), m["crimson"])
        # Two illuminated brass-framed movie poster vitrines per wing
        for px in (sgn * 9.80, sgn * 13.60):
            b.box((px, 2.05, S + 0.05), (1.96, 2.50, 0.14), m["brass"])
            b.box((px, 2.05, S + 0.10), (1.68, 2.20, 0.08), m["poster"])
            b.box((px, 3.42, S + 0.08), (2.06, 0.16, 0.18), m["teal"])
        # Recessed vestibule side cheek walls (x = +-7.60, z = +13.40 .. +17.50) with poster cases!
        vx = sgn * 7.60
        b.box((vx, (FLOOR_Y + 5.60) / 2, (VES_Z + S) / 2), (T, 5.60 - FLOOR_Y, S - VES_Z), m["terracotta"], solid=True)
        b.box((vx - sgn * 0.24, 2.05, 15.45), (0.12, 2.50, 2.40), m["brass"])
        b.box((vx - sgn * 0.28, 2.05, 15.45), (0.08, 2.20, 2.10), m["poster"])

    # Recessed Inner Lobby Entrance Wall (z = +13.40, x = -7.60 .. +7.60):
    # TWO wide open walk-in lobby doorways (x = -3.40 & +3.40, each 2.40 x 2.60 m!)
    b.wall("x", VES_Z, -7.60, 7.60, 5.60, m["terracotta"],
           gaps=[(-3.40, 2.40, FLOOR_Y, FLOOR_Y + 2.60), (3.40, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (0.0, 2.40, 1.10, 3.40)],
           thick=0.36, bottom=FLOOR_Y)
    # Central glazed lobby window behind ticket booth + brass transom headers over both open entrances
    b.box((0.0, 2.25, VES_Z), (2.40, 2.30, 0.06), m["glass"])
    b.hit((0.0, 2.25, VES_Z), (2.40, 2.30, 0.14))
    b.box((0.0, 2.25, VES_Z + 0.14), (2.56, 2.46, 0.08), m["brass"])
    b.box((0.0, 2.25, VES_Z + 0.16), (2.28, 2.18, 0.08), m["glass"])
    for dx in (-3.40, 3.40):
        b.box((dx, FLOOR_Y + 2.74, VES_Z + 0.12), (2.68, 0.26, 0.28), m["brass"])
        # Swung-in crimson & brass double `door` leaves folded cleanly inside each lobby doorway
        for ds in (-1, 1):
            b.box((dx + ds * 1.12, FLOOR_Y + 1.28, VES_Z - 0.62), (0.08, 2.52, 1.06), m["door"])
    # Vestibule coffered ceiling at y = 3.55 m with warm amber bulb strips
    b.box((0.0, 3.66, (VES_Z + S) / 2), (15.20, 0.22, S - VES_Z), m["plaster"], solid=True)
    for lz in (14.50, 16.30):
        b.box((0.0, 3.53, lz), (12.00, 0.06, 0.24), m["lantern"])

    # Freestanding Art Deco Ticket Booth (x = 0.0, z = +16.10; leaves 2.80 m walkway on BOTH sides!)
    b.box((0.0, FLOOR_Y + 0.52, 16.10), (1.90, 1.04, 1.70), m["crimson"], solid=True)
    b.box((0.0, FLOOR_Y + 1.08, 16.10), (2.06, 0.12, 1.86), m["brass"])
    b.box((0.0, FLOOR_Y + 1.72, 16.10), (1.68, 1.16, 1.48), m["glass"])
    b.hit((0.0, FLOOR_Y + 1.72, 16.10), (1.74, 1.16, 1.54))
    for sx in (-0.82, 0.82):
        for sz in (-0.72, 0.72):
            b.box((sx, FLOOR_Y + 1.72, 16.10 + sz), (0.12, 1.24, 0.12), m["brass"])
    b.box((0.0, FLOOR_Y + 2.40, 16.10), (2.10, 0.24, 1.90), m["teal"], solid=True)
    b.box((0.0, FLOOR_Y + 2.66, 16.10), (1.50, 0.28, 1.30), m["brass"])

    # --- Projecting Art Deco Marquee Over the Pavement (+Z = +17.50 .. +21.10, y = 3.55 .. 5.45 m) ---
    # Trapezoidal marquee body: 18.80 m wide at facade tapering to 14.00 m at front edge (blank panels!)
    MARQ_Y0, MARQ_Y1 = 3.55, 5.45
    marq_poly = [(-9.40, S), (-7.00, S + 3.60), (7.00, S + 3.60), (9.40, S)]
    b.slab(marq_poly, MARQ_Y0, MARQ_Y1, m["crimson"], solid=True)
    # Top and bottom projecting brass & teal Art Deco marquee cornice trims
    marq_trim = [(-9.60, S), (-7.18, S + 3.74), (7.18, S + 3.74), (9.60, S)]
    b.slab(marq_trim, MARQ_Y0 - 0.10, MARQ_Y0 + 0.18, m["brass"], solid=True)
    b.slab(marq_trim, MARQ_Y1 - 0.18, MARQ_Y1 + 0.16, m["brass"], solid=True)
    b.slab([(-9.48, S), (-7.06, S + 3.64), (7.06, S + 3.64), (9.48, S)], MARQ_Y1 + 0.16, MARQ_Y1 + 0.36, m["teal"], solid=True)
    # BLANK cream backlit marquee readerboard panels: front face + left & right angled side faces!
    b.box((0.0, (MARQ_Y0 + MARQ_Y1) / 2, S + 3.63), (12.80, 1.28, 0.08), m["sign_panel"])
    # Left angled marquee blank sign panel (along (-9.40, S) -> (-7.00, S+3.60))
    b.slab([(-9.18, S + 0.42), (-7.24, S + 3.34), (-7.32, S + 3.38), (-9.26, S + 0.46)],
           MARQ_Y0 + 0.30, MARQ_Y1 - 0.30, m["sign_panel"])
    # Right angled marquee blank sign panel (along (7.00, S+3.60) -> (9.40, S))
    b.slab([(7.24, S + 3.34), (9.18, S + 0.42), (9.26, S + 0.46), (7.32, S + 3.38)],
           MARQ_Y0 + 0.30, MARQ_Y1 - 0.30, m["sign_panel"])
    # Illuminated under-marquee soffit light ribs
    for sz in (S + 0.90, S + 1.90, S + 2.90):
        sw = 15.60 - (sz - S) * 1.15
        b.box((0.0, MARQ_Y0 - 0.05, sz), (sw, 0.06, 0.24), m["lantern"])
    # Four diagonal steel suspension tie-rods anchoring marquee to facade (zero pavement posts!)
    for rx, mx in ((-6.80, -6.20), (-2.60, -2.60), (2.60, 2.60), (6.80, 6.20)):
        b.beam((rx, 8.20, S), (mx, MARQ_Y1 + 0.10, S + 3.10), 0.10, 0.10, m["steel"])

    # --- Tall Art Deco Vertical Blade Sign Fin Above Marquee (blank cream vertical panel!) ---
    b.box((0.0, 11.70, S + 1.10), (0.64, 12.00, 2.20), m["teal"], solid=True)
    b.box((0.0, 11.70, S + 1.10), (0.72, 10.60, 1.56), m["sign_panel"])
    b.box((0.0, 11.70, S + 2.24), (0.78, 12.20, 0.18), m["brass"])
    b.box((0.0, 17.85, S + 1.10), (0.84, 0.50, 2.36), m["brass"], solid=True)
    b.box((0.0, 18.45, S + 0.95), (0.62, 0.72, 1.60), m["crimson"], solid=True)

    # --- Upper Art Deco Terracotta Front Facade (+Z = +17.50, y = 5.60 .. 18.60 m) ---
    # Full front decorative skin (recessed windows sit proudly in front of backing wall at z = S - 0.25)
    b.box((0.0, 10.90, S - 0.32), (WX, 10.60, 0.30), m["terracotta"])
    # Fluted Art Deco vertical terracotta pilasters framing 6 upper bays + central grand crown
    for px, pw, ph in (
        (-15.30, 1.40, 16.50), (-11.60, 1.00, 16.50), (-7.90, 1.10, 16.80), (-3.80, 1.30, 17.60),
        (3.80, 1.30, 17.60), (7.90, 1.10, 16.80), (11.60, 1.00, 16.50), (15.30, 1.40, 16.50),
    ):
        b.box((px, (5.60 + ph) / 2, S - 0.02), (pw, ph - 5.60, 0.42), m["terracotta_light"])
    # Upper tall Art Deco window ribbons with teal-and-gold spandrels
    for ux in (-13.45, -9.75, -5.85, 5.85, 9.75, 13.45):
        b.box((ux, 10.70, S - 0.12), (2.10, 8.60, 0.08), m["glass"])
        b.box((ux, 10.70, S - 0.06), (0.08, 8.60, 0.06), m["brass"])
        for sy in (9.20, 12.40):
            b.box((ux, sy, S - 0.08), (2.14, 0.95, 0.12), m["teal"])
            b.box((ux, sy, S - 0.01), (1.30, 0.34, 0.08), m["brass"])
        b.box((ux, 6.32, S + 0.02), (2.28, 0.18, 0.16), m["terracotta_light"])
    # Central decorative Art Deco terracotta relief panel flanking the vertical blade fin
    for cx in (-1.95, 1.95):
        b.box((cx, 11.40, S - 0.08), (1.60, 9.80, 0.12), m["teal"])
        b.box((cx, 11.40, S - 0.01), (0.24, 9.40, 0.10), m["brass"])
    # Stepped Art Deco parapet crown (y = 16.20 .. 18.60 m)
    b.box((0.0, 16.40, S - 0.05), (WX + 0.30, 0.44, 0.62), m["terracotta_light"], solid=True)
    b.box((0.0, 17.05, S - 0.06), (17.20, 0.90, 0.56), m["terracotta_light"], solid=True)
    b.box((0.0, 17.90, S - 0.06), (9.40, 0.90, 0.58), m["terracotta_light"], solid=True)
    b.box((0.0, 18.48, S - 0.02), (9.80, 0.24, 0.68), m["brass"], solid=True)
    b.box((0.0, 17.56, S - 0.02), (17.60, 0.18, 0.64), m["brass"], solid=True)

    # --- Walkable Grand Lobby Interior (z = +5.40 .. +13.40, y = 0.08 .. 6.80 m) ---
    # Interior coffered ceiling gold trim strips
    for lz in (7.40, 9.80, 11.80):
        b.box((0.0, LOBBY_CEIL_Y - 0.26, lz), (WX - 1.20, 0.18, 0.32), m["brass"])
    # Central Art Deco Popcorn & Concession Stand (x = 0.0, z = +8.60, clear 4 m aisles on all sides!)
    b.box((0.0, FLOOR_Y + 0.54, 8.60), (6.40, 1.08, 1.40), m["crimson"], solid=True)
    b.box((0.0, FLOOR_Y + 1.12, 8.60), (6.60, 0.10, 1.56), m["terracotta_light"], solid=True)
    b.box((-1.60, FLOOR_Y + 1.52, 8.60), (1.80, 0.72, 0.92), m["lantern"], solid=True)   # warm popcorn warmer
    b.box((1.60, FLOOR_Y + 1.44, 8.60), (2.20, 0.56, 0.92), m["glass"], solid=True)      # candy display case
    # Back lobby wall (z = +5.40): 3 pairs of shut crimson-and-brass auditorium doors + poster niches
    for ax in (-6.80, 0.0, 6.80):
        b.box((ax, FLOOR_Y + 1.40, LOBBY_BACK_Z + 0.12), (2.80, 2.80, 0.20), m["door"], solid=True)
        b.box((ax, FLOOR_Y + 1.40, LOBBY_BACK_Z + 0.24), (0.08, 2.74, 0.08), m["brass"])
        b.box((ax, FLOOR_Y + 2.94, LOBBY_BACK_Z + 0.16), (3.10, 0.28, 0.24), m["brass"])
    for px in (-10.80, -3.40, 3.40, 10.80):
        b.box((px, 2.30, LOBBY_BACK_Z + 0.08), (1.80, 2.40, 0.12), m["brass"])
        b.box((px, 2.30, LOBBY_BACK_Z + 0.14), (1.54, 2.12, 0.06), m["poster"])
    # Decorative flanking lobby piers framing the outer wings
    for sx in (-10.40, 10.40):
        for sz in (7.40, 11.40):
            b.box((sx, (FLOOR_Y + LOBBY_CEIL_Y - 0.18) / 2, sz), (0.66, LOBBY_CEIL_Y - 0.18 - FLOOR_Y, 0.66),
                  m["terracotta_light"], solid=True)

    notes = (
        "Oxgate Downtown Movie Palace (32.00 x 35.00 m building footprint plus 3.60 m projecting marquee "
        "over pavement; terracotta facade 16.20 m, stepped crown 18.60 m, rear stage fly-tower 22.60 m). "
        "1920s/30s Midwest Art Deco theater in cream glazed terracotta, teal enamel, crimson, and brass, "
        "with a tie-rod suspended trapezoidal marquee holding three BLANK backlit readerboard panels "
        "and a tall blank vertical blade fin. Recessed terrazzo ticket vestibule with freestanding ticket "
        "booth flanked by two open walk-in lobby doorways (2.40 x 2.60 m, swung-in `door` leaves) opening "
        "into a walkable crimson-carpeted grand lobby with concession counter, poster cases, and shut "
        "auditorium doors. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_movie_palace", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_movie_palace", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
