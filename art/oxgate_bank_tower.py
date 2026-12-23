"""Oxgate Landmark: First National Bank Tower (24.00 x 35.00 m, ten storeys, ~48 m tall),
the tallest building downtown, with a walkable double-height marble banking hall and shut upper floors.

Run with:  python3 art/build.py oxgate_bank_tower
Writes mods/base/models/oxgate_bank_tower.glb and art/data/oxgate_bank_tower.json.

A classic 1920s Midwest Art Deco / Chicago-School Indiana-limestone skyscraper:
  * Footprint: 24.00 m wide along X (-12.00 .. +12.00) by 35.00 m deep along Z (-17.50 .. +17.50).
  * Double-height monumental banking-hall base (floors 1-2, y = 0.08 .. 8.20 m) on a polished
    dark-granite plinth with tall bronze-mullioned windows, fluted limestone pilasters, blank
    carved sign frieze over the South Main Street entrance, and a wide open walk-in bronze portal
    (3.20 x 3.40 m, swung-in bronze/glass `door` leaves inside).
  * Six-storey vertical-pier limestone office shaft (floors 3-8, y = 8.20 .. 31.00 m) with dark
    bronze spandrel panels linking tall window ribbons on all four sides.
  * Stepped Art Deco setback crown (floors 9-10, y = 31.00 .. 39.80 m), rooftop mechanical
    penthouse (43.20 m), illuminated amber-glass lantern crown, and bronze finial mast (48.2 m).
  * Walkable double-height marble banking hall with flanking teller counters behind brass grilles,
    central check-writing desk, monumental round steel vault door on the north rear wall, and shut
    bronze elevator doors signalling the closed upper office storeys.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Main Street front faces +Z).
Zero on ground at the centre of the 24.00 x 35.00 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d6cfc1",
    "limestone_light": "#e6e1d5",
    "limestone_dark": "#b4ac9d",
    "granite": "#4a4d50",
    "spandrel": "#343b3e",
    "bronze": "#4a3f30",
    "brass": "#caa247",
    "steel": "#788088",
    "glass": "#22333d",
    "lantern": "#e6b865",
    "roof": "#3d4145",
    "marble": "#e2ddd2",
    "marble_green": "#3a5448",
    "mahogany": "#543022",
    "plaster": "#ede8dd",
    "door": "#4a3829",
    "sign_panel": "#ded8ca",
    "dark": "#1c1e20",
}

WX, WZ = 24.00, 35.00
W, E = -WX / 2, WX / 2             # -12.00 .. +12.00
N, S = -WZ / 2, WZ / 2             # -17.50 .. +17.50
T = 0.48

FLOOR_Y = 0.08
BASE_TOP_Y = 8.20                  # Floors 1-2 double-height banking hall
SHAFT_TOP_Y = 31.00                # Floors 3-8 (6 x 3.80 m)
F9_TOP_Y = 35.20                   # Floor 9 setback
F10_TOP_Y = 39.80                  # Floor 10 setback


def _ribbon_windows_ns(b, m, xs, z_face, sgn, y_start, floors_n, floor_h, win_w=1.80, win_h=2.25):
    """Vertical recessed window ribbons with dark bronze spandrel panels on North/South shaft walls."""
    z_glass = z_face - sgn * 0.14
    z_spand = z_face - sgn * 0.10
    for ux in xs:
        # Full vertical recessed channel glass + spandrel bands
        for k in range(floors_n):
            fy0 = y_start + k * floor_h
            wy0 = fy0 + 0.72
            wy1 = wy0 + win_h
            b.box((ux, (wy0 + wy1) / 2, z_glass), (win_w, win_h, 0.06), m["glass"])
            b.box((ux, (wy0 + wy1) / 2, z_face - sgn * 0.05), (0.07, win_h, 0.05), m["bronze"])
            b.box((ux, wy0 - 0.06, z_face + sgn * 0.03), (win_w + 0.14, 0.12, 0.12), m["limestone_light"])
            if k < floors_n - 1:
                sp_y0 = wy1
                sp_y1 = fy0 + floor_h + 0.66
                b.box((ux, (sp_y0 + sp_y1) / 2, z_spand), (win_w + 0.04, sp_y1 - sp_y0, 0.12), m["spandrel"])


def _ribbon_windows_ew(b, m, zs, x_face, sgn, y_start, floors_n, floor_h, win_w=2.00, win_h=2.25):
    """Vertical recessed window ribbons with dark bronze spandrel panels on East/West shaft walls."""
    x_glass = x_face - sgn * 0.14
    x_spand = x_face - sgn * 0.10
    for uz in zs:
        for k in range(floors_n):
            fy0 = y_start + k * floor_h
            wy0 = fy0 + 0.72
            wy1 = wy0 + win_h
            b.box((x_glass, (wy0 + wy1) / 2, uz), (0.06, win_h, win_w), m["glass"])
            b.box((x_face - sgn * 0.05, (wy0 + wy1) / 2, uz), (0.05, win_h, 0.07), m["bronze"])
            b.box((x_face + sgn * 0.03, wy0 - 0.06, uz), (0.12, 0.12, win_w + 0.14), m["limestone_light"])
            if k < floors_n - 1:
                sp_y0 = wy1
                sp_y1 = fy0 + floor_h + 0.66
                b.box((x_spand, (sp_y0 + sp_y1) / 2, uz), (0.12, sp_y1 - sp_y0, win_w + 0.04), m["spandrel"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.25 if role in ("glass", "brass", "marble", "granite", "steel", "lantern") else 0.85)
         for role, c in COLOURS.items()}
    b = Build("oxgate_bank_tower")
    b.first = m["limestone"]

    # --- Foundation slab (-0.50 .. +0.08 m) & Marble Banking Hall Floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX, FLOOR_Y + 0.50, WZ), m["granite"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["marble"])
    # Dark green marble floor border & central nave inlay
    b.box((0.0, FLOOR_Y + 0.022, 0.0), (14.40, 0.02, 24.40), m["marble_green"])
    b.box((0.0, FLOOR_Y + 0.026, 0.0), (13.40, 0.02, 23.40), m["marble"])
    b.box((0.0, FLOOR_Y + 0.030, 1.00), (4.60, 0.02, 12.00), m["marble_green"])
    b.box((0.0, FLOOR_Y + 0.034, 1.00), (3.80, 0.02, 11.20), m["marble"])

    # --- Base Storeys (Floors 1-2, Double-Height Banking Hall, y = 0.08 .. 8.20 m) ---
    # South Main Street Front (+Z = +17.50): grand open walk-in bronze portal + 4 tall banking windows
    s_bays = (-8.20, -4.40, 4.40, 8.20)
    b.wall("x", S - T / 2, W, E, BASE_TOP_Y, m["limestone"],
           gaps=[(0.0, 3.20, FLOOR_Y, FLOOR_Y + 3.40), (0.0, 3.20, 3.80, 6.20)] +
                [(x, 2.20, 1.45, 6.45) for x in s_bays],
           thick=T, bottom=FLOOR_Y)
    # Polished granite base plinth (broken cleanly at the 3.20 m open main entrance!)
    b.box((-6.80, 0.72, S + 0.04), (10.40, 1.36, 0.14), m["granite"])
    b.box((6.80, 0.72, S + 0.04), (10.40, 1.36, 0.14), m["granite"])
    # Grand Main Street bronze portal surround, transom grille, blank carved sign band & swung-in doors
    b.box((-1.86, 3.40, S + 0.08), (0.52, 6.64, 0.24), m["granite"], solid=True)
    b.box((1.86, 3.40, S + 0.08), (0.52, 6.64, 0.24), m["granite"], solid=True)
    b.box((0.0, 6.56, S + 0.10), (4.40, 0.44, 0.28), m["limestone_light"])
    b.box((0.0, 3.60, S - 0.06), (3.40, 0.32, 0.24), m["bronze"], solid=True)
    b.box((0.0, 5.00, S - T / 2), (3.20, 2.40, 0.06), m["glass"])
    b.hit((0.0, 5.00, S - T / 2), (3.20, 2.40, 0.14))
    for gx in (-0.95, 0.0, 0.95):
        b.box((gx, 5.00, S - 0.12), (0.09, 2.40, 0.08), m["brass"])
    b.box((0.0, 5.00, S - 0.12), (3.20, 0.09, 0.08), m["brass"])
    # Swung-in double bronze & glass `door` leaves folded cleanly inside portal
    for ds in (-1, 1):
        b.box((ds * 1.52, FLOOR_Y + 1.66, S - T - 0.74), (0.08, 3.30, 1.40), m["door"])
    # Blank carved stone sign band above Main Street entrance with bronze frame
    b.box((0.0, 7.36, S + 0.05), (11.84, 0.84, 0.12), m["bronze"])
    b.box((0.0, 7.36, S + 0.09), (11.60, 0.68, 0.10), m["sign_panel"])
    # Tall banking-hall windows on South front
    for ux in s_bays:
        b.box((ux, 3.95, S - T / 2), (2.20, 5.00, 0.06), m["glass"])
        b.hit((ux, 3.95, S - T / 2), (2.20, 5.00, 0.14))
        b.box((ux, 1.38, S + 0.06), (2.46, 0.18, 0.18), m["limestone_light"])
        b.box((ux, 6.56, S + 0.06), (2.52, 0.26, 0.18), m["limestone_light"])
        for wy in (3.10, 4.85):
            b.box((ux, wy, S - 0.10), (2.20, 0.09, 0.08), m["bronze"])
        b.box((ux, 3.95, S - 0.10), (0.09, 5.00, 0.08), m["bronze"])

    # West (-X) & East (+X) Base Facades: 7 tall double-height banking-hall windows each
    ew_bays = (-13.20, -8.80, -4.40, 0.0, 4.40, 8.80, 13.20)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2), N, S, BASE_TOP_Y, m["limestone"],
               gaps=[(z, 2.30, 1.45, 6.45) for z in ew_bays], thick=T, bottom=FLOOR_Y)
        b.box((xf + sgn * 0.04, 0.72, 0.0), (0.14, 1.36, WZ + 0.08), m["granite"])
        for uz in ew_bays:
            b.box((xf - sgn * (T / 2), 3.95, uz), (0.06, 5.00, 2.30), m["glass"])
            b.hit((xf - sgn * (T / 2), 3.95, uz), (0.14, 5.00, 2.30))
            b.box((xf + sgn * 0.06, 1.38, uz), (0.18, 0.18, 2.56), m["limestone_light"])
            b.box((xf + sgn * 0.06, 6.56, uz), (0.18, 0.26, 2.60), m["limestone_light"])
            for wy in (3.10, 4.85):
                b.box((xf - sgn * 0.10, wy, uz), (0.08, 0.09, 2.30), m["bronze"])
            b.box((xf - sgn * 0.10, 3.95, uz), (0.08, 5.00, 0.09), m["bronze"])

    # North Alley Base Wall (-Z = -17.50): solid granite/limestone vault back with service door & high windows
    b.wall("x", N + T / 2, W, E, BASE_TOP_Y, m["limestone_dark"],
           gaps=[(x, 1.80, 4.20, 6.45) for x in (-8.20, -4.40, 4.40, 8.20)], thick=T, bottom=FLOOR_Y)
    b.box((0.0, 0.72, N - 0.04), (WX + 0.08, 1.36, 0.14), m["granite"])
    b.box((8.20, FLOOR_Y + 1.25, N - 0.02), (1.40, 2.50, 0.12), m["steel"])     # shut service door
    for ux in (-8.20, -4.40, 4.40, 8.20):
        b.box((ux, 5.32, N + T / 2), (1.80, 2.25, 0.06), m["glass"])
        b.hit((ux, 5.32, N + T / 2), (1.80, 2.25, 0.14))
        b.box((ux, 4.14, N - 0.05), (2.00, 0.14, 0.14), m["limestone_light"])

    # Heavy Art Deco Base Belt Course & Corner Pilasters (y = 8.20 m)
    b.box((0.0, BASE_TOP_Y, 0.0), (WX + 0.56, 0.56, WZ + 0.56), m["limestone_light"], solid=True)

    # --- Tower Shaft (Floors 3-8, y = 8.20 .. 31.00 m, solid upper mass with vertical stone piers) ---
    # Core shaft recessed 0.22 m behind facade face so recessed window ribbons & spandrels never z-fight
    SH_W, SH_D = WX - 0.44, WZ - 0.44
    b.box((0.0, (BASE_TOP_Y + SHAFT_TOP_Y) / 2, 0.0), (SH_W, SHAFT_TOP_Y - BASE_TOP_Y, SH_D), m["limestone"], solid=True)
    # Continuous vertical limestone piers rising from y = 8.48 to 31.30 on all 4 faces
    ns_shaft_xs = (-8.20, -4.10, 0.0, 4.10, 8.20)
    ew_shaft_zs = (-13.20, -8.80, -4.40, 0.0, 4.40, 8.80, 13.20)
    ns_pier_xs = (-11.15, -6.15, -2.05, 2.05, 6.15, 11.15)
    ew_pier_zs = (-16.55, -11.00, -6.60, -2.20, 2.20, 6.60, 11.00, 16.55)
    sh_h = SHAFT_TOP_Y - BASE_TOP_Y
    sh_ym = (BASE_TOP_Y + SHAFT_TOP_Y) / 2
    for px in ns_pier_xs:
        pw = 1.70 if abs(px) > 10 else 1.24
        for sgn, zf in ((-1, N), (1, S)):
            b.box((px, sh_ym, zf - sgn * 0.06), (pw, sh_h, 0.38), m["limestone_light"])
    for pz in ew_pier_zs:
        pw = 1.90 if abs(pz) > 15 else 1.24
        for sgn, xf in ((-1, W), (1, E)):
            b.box((xf - sgn * 0.06, sh_ym, pz), (0.38, sh_h, pw), m["limestone_light"])
    # Vertical ribbon windows + dark bronze spandrels on all 4 shaft faces (6 floors x 3.80 m)
    for sgn, zf in ((-1, N), (1, S)):
        _ribbon_windows_ns(b, m, ns_shaft_xs, zf, sgn, BASE_TOP_Y, 6, 3.80, win_w=2.10, win_h=2.25)
    for sgn, xf in ((-1, W), (1, E)):
        _ribbon_windows_ew(b, m, ew_shaft_zs, xf, sgn, BASE_TOP_Y, 6, 3.80, win_w=2.20, win_h=2.25)
    # Floor 8 crown cornice & Art Deco corner finials
    b.box((0.0, SHAFT_TOP_Y, 0.0), (WX + 0.44, 0.48, WZ + 0.44), m["limestone_light"], solid=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (WX / 2 - 0.55), SHAFT_TOP_Y + 0.72, sz * (WZ / 2 - 0.55)), (1.20, 1.00, 1.20), m["limestone_light"], solid=True)

    # --- Floor 9 Setback (y = 31.00 .. 35.20 m, 22.0 x 31.8 m) ---
    F9_W, F9_D = 22.00, 31.80
    b.box((0.0, (SHAFT_TOP_Y + F9_TOP_Y) / 2, 0.0), (F9_W, F9_TOP_Y - SHAFT_TOP_Y, F9_D), m["limestone"], solid=True)
    for sgn, zf in ((-1, -F9_D / 2), (1, F9_D / 2)):
        for ux in (-7.60, -3.80, 0.0, 3.80, 7.60):
            b.box((ux, 33.15, zf + sgn * 0.03), (2.00, 2.50, 0.08), m["glass"])
            b.box((ux, 33.15, zf + sgn * 0.06), (0.08, 2.50, 0.06), m["bronze"])
            b.box((ux, 31.84, zf + sgn * 0.08), (2.18, 0.14, 0.14), m["limestone_light"])
    for sgn, xf in ((-1, -F9_W / 2), (1, F9_W / 2)):
        for uz in (-11.60, -7.75, -3.88, 0.0, 3.88, 7.75, 11.60):
            b.box((xf + sgn * 0.03, 33.15, uz), (0.08, 2.50, 2.05), m["glass"])
            b.box((xf + sgn * 0.06, 33.15, uz), (0.06, 2.50, 0.08), m["bronze"])
            b.box((xf + sgn * 0.08, 31.84, uz), (0.14, 0.14, 2.22), m["limestone_light"])
    b.box((0.0, F9_TOP_Y, 0.0), (F9_W + 0.56, 0.42, F9_D + 0.56), m["limestone_light"], solid=True)
    # Bronze decorative railing parapet on Floor 9 terrace
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (F9_W / 2 - 0.50), F9_TOP_Y + 0.65, sz * (F9_D / 2 - 0.50)), (1.10, 0.90, 1.10), m["limestone_light"], solid=True)

    # --- Floor 10 Executive Setback (y = 35.20 .. 39.80 m, 18.6 x 25.8 m) ---
    F10_W, F10_D = 18.60, 25.80
    b.box((0.0, (F9_TOP_Y + F10_TOP_Y) / 2, 0.0), (F10_W, F10_TOP_Y - F9_TOP_Y, F10_D), m["limestone"], solid=True)
    for sgn, zf in ((-1, -F10_D / 2), (1, F10_D / 2)):
        for ux in (-5.80, -1.95, 1.95, 5.80):
            b.box((ux, 37.55, zf + sgn * 0.03), (2.10, 2.75, 0.08), m["glass"])
            b.box((ux, 37.55, zf + sgn * 0.06), (0.08, 2.75, 0.06), m["brass"])
            b.box((ux, 36.12, zf + sgn * 0.08), (2.28, 0.14, 0.14), m["limestone_light"])
    for sgn, xf in ((-1, -F10_W / 2), (1, F10_W / 2)):
        for uz in (-9.00, -4.50, 0.0, 4.50, 9.00):
            b.box((xf + sgn * 0.03, 37.55, uz), (0.08, 2.75, 2.20), m["glass"])
            b.box((xf + sgn * 0.06, 37.55, uz), (0.06, 2.75, 0.08), m["brass"])
            b.box((xf + sgn * 0.08, 36.12, uz), (0.14, 0.14, 2.38), m["limestone_light"])
    # Art Deco fluted crown parapet & brass chevron frieze band
    b.box((0.0, F10_TOP_Y - 0.12, 0.0), (F10_W + 0.44, 0.28, F10_D + 0.44), m["brass"])
    b.box((0.0, F10_TOP_Y + 0.24, 0.0), (F10_W + 0.62, 0.46, F10_D + 0.62), m["limestone_light"], solid=True)
    b.box((0.0, F10_TOP_Y + 0.50, 0.0), (F10_W - 0.60, 0.14, F10_D - 0.60), m["roof"])

    # --- Rooftop Mechanical Penthouse, Illuminated Art Deco Lantern & Spire (y = 39.8 .. 48.2 m) ---
    b.box((0.0, 41.60, 0.0), (11.60, 3.60, 14.40), m["limestone"], solid=True)
    b.box((0.0, 43.52, 0.0), (12.20, 0.34, 15.00), m["limestone_light"], solid=True)
    # Stepped corner fins on penthouse
    for sx in (-5.50, 5.50):
        for sz in (-6.90, 6.90):
            b.box((sx, 41.80, sz), (1.05, 4.00, 1.05), m["limestone_light"], solid=True)
    # Art Deco amber-glass beacon lantern (y = 43.69 .. 45.75 m)
    b.box((0.0, 44.72, 0.0), (5.60, 2.06, 5.60), m["lantern"], solid=True)
    for sx in (-2.75, 2.75):
        for sz in (-2.75, 2.75):
            b.box((sx, 44.75, sz), (0.58, 2.15, 0.58), m["limestone_light"], solid=True)
    b.box((0.0, 45.92, 0.0), (6.30, 0.36, 6.30), m["limestone_light"], solid=True)
    # Stepped brass crown pyramid & mast spire
    b.seen.prism((0.0, 0.0, 46.10, 4.40, 4.40), (0.0, 0.0, 47.00, 1.40, 1.40), m["brass"])
    b.solid.prism((0.0, 0.0, 46.10, 4.40, 4.40), (0.0, 0.0, 47.00, 1.40, 1.40), b.first)
    b.seen.lathe((0.0, 0.0), [(47.00, 0.24), (47.35, 0.14), (48.20, 0.0)], 8, m["bronze"])

    # --- Walkable Double-Height Banking Hall Interior (y = 0.08 .. 7.60 m) ---
    b.box((0.0, 7.72, 0.0), (WX - 2 * T, 0.32, WZ - 2 * T), m["plaster"], solid=True)
    # Coffered ceiling beams
    for cz in (-10.0, -3.5, 3.0, 9.5):
        b.box((0.0, 7.42, cz), (WX - 2 * T, 0.32, 0.44), m["limestone_light"])
    # Two rows of monumental interior marble columns framing the central banking nave
    for cx in (-6.20, 6.20):
        for cz in (-9.50, -3.00, 3.50, 10.00):
            b.box((cx, 0.46, cz), (0.86, 0.76, 0.86), m["marble_green"], solid=True)
            b.seen.lathe((cx, -cz), [(0.84, 0.34), (7.05, 0.30)], 12, m["limestone_light"])
            b.hit((cx, 3.90, cz), (0.72, 6.80, 0.72))
            b.box((cx, 7.26, cz), (0.92, 0.42, 0.92), m["limestone_light"])
    # Flanking marble & mahogany teller counters with brass grille bars (West & East aisles)
    for sgn in (-1, 1):
        tx = sgn * 8.20
        b.box((tx, FLOOR_Y + 0.56, 1.50), (1.05, 1.12, 16.00), m["marble_green"], solid=True)
        b.box((tx, FLOOR_Y + 1.16, 1.50), (1.20, 0.10, 16.20), m["mahogany"], solid=True)
        # Brass teller cage header & stanchions
        b.box((tx - sgn * 0.48, FLOOR_Y + 2.25, 1.50), (0.10, 0.14, 16.00), m["brass"])
        for tz in (-6.20, -3.10, 0.0, 3.10, 6.20, 9.30):
            b.box((tx - sgn * 0.48, FLOOR_Y + 1.72, tz), (0.08, 1.04, 0.08), m["brass"])
    # Central mahogany check-writing desk island (clear 4.5 m aisles on all sides)
    b.box((0.0, FLOOR_Y + 0.52, 3.50), (1.60, 1.04, 4.80), m["mahogany"], solid=True)
    b.box((0.0, FLOOR_Y + 1.07, 3.50), (1.74, 0.08, 4.94), m["marble"])
    # Monumental round steel Bank Vault Door on the rear North wall (x = -2.20, z = -16.80)
    b.box((-2.20, FLOOR_Y + 2.20, N + T + 0.25), (4.60, 4.40, 0.50), m["granite"], solid=True)
    b.box((-2.20, FLOOR_Y + 1.90, N + T + 0.56), (2.70, 2.70, 0.22), m["steel"], solid=True)
    b.box((-2.20, FLOOR_Y + 1.90, N + T + 0.70), (1.50, 1.50, 0.10), m["brass"])
    # Shut Bronze Elevator Lobby Bank on the NE rear wall (x = 5.40, 8.20 — upper floors shut!)
    for ex in (4.60, 7.60):
        b.box((ex, FLOOR_Y + 1.40, N + T + 0.10), (1.70, 2.80, 0.20), m["bronze"], solid=True)
        b.box((ex, FLOOR_Y + 1.40, N + T + 0.22), (0.06, 2.74, 0.06), m["dark"])
        b.box((ex, FLOOR_Y + 3.05, N + T + 0.14), (0.90, 0.42, 0.10), m["brass"])

    notes = (
        "Oxgate First National Bank Tower (24.00 x 35.00 m footprint, ten storeys, 48.20 m to finial "
        "spire — tallest building downtown). Classic 1920s Midwest Art Deco / Chicago-School Indiana "
        "limestone skyscraper with polished granite plinth, double-height banking-hall base, six-storey "
        "vertical-pier office shaft with dark bronze spandrels, stepped 9th/10th-floor crown setbacks, "
        "illuminated amber-glass rooftop lantern, and bronze spire. Open walk-in Main Street bronze "
        "portal (3.20 x 3.40 m, swung-in `door` leaves) opening into a walkable double-height marble "
        "banking hall with brass-grilled teller counters, check desk, rear steel vault door, and shut "
        "bronze elevator doors (upper floors closed). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_bank_tower", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_bank_tower", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0, 22.0, 0.0)))


if __name__ == "__main__":
    build()
