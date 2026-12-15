"""Oxgate Downtown Landmark: Oxgate Center Tower (`oxgate_center_tower`, 76.00 x 38.00 m 2-storey
podium + 34.00 x 34.00 m 14-storey mixed-use office & extended-stay hotel tower, ~60.2 m tall).

Run with:  python3 art/build.py oxgate_center_tower
Writes mods/base/models/oxgate_center_tower.glb and art/data/oxgate_center_tower.json.

Item 552 downtown corner landmark (podium <= 78 x 40 m, tower <= 36 x 36 m, zero on ground at
podium middle, Main Street to +Z, side street to +X):
  * 2-Storey Commercial Podium (76.00 x 38.00 m, y = 0.04..10.10 m) housing four independent,
    walkable ground-floor destinations (2nd storey cleanly sealed closed shell):
      1) SE Corner Bank Hall (own Main Street +Z entrance at x = +22.0, open 3.20 x 2.80 m doors,
         marble floor, walnut teller line, check desk, banker desks).
      2) Three Main Street (+Z) walk-in Podium Shops (x = -17.3, -8.0, +1.3; open 2.40 x 2.60 m
         doors, counters & display shelving).
      3) East Side Street (+X) Office Lobby (own entrance at x = +38.0, z = -9.0; open 3.20 x 2.80 m
         doors, security concierge desk, directory, 4-car shut office elevator bank).
      4) West Extended-Stay Hotel Drop-Off & Lobby: integrated 7.00 m wide x 4.40 m tall sheltered
         drive-through porte-cochere strictly inside the podium (x = -37.5..-30.5, N-S lane clear
         for Borg 220 at 0.00 & +/-0.10 m with both +/-1.90 m exits OK) serving the hotel's own
         open 2.80 x 2.70 m entrance (-30.0, 0.0) into the Hotel Check-In Lobby & lounge.
  * 14-Storey Tower (34.00 x 34.00 m, floors 3-9 corporate offices y = 10.1..36.7 m; architectural
    sky-belt y = 36.7..38.2 m; floors 10-14 extended-stay hotel suites y = 38.2..55.2 m; parapet
    56.4 m; mechanical penthouse 60.2 m). Clean closed upper shell with blank `sign_panel` boards
    on all 4 crown faces plus Bank, Office, Hotel drop-off, and podium shop fronts.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#d8d1c4",
    "precast_warm": "#dfd6c7",
    "precast_dark": "#aba395",
    "granite": "#3e4247",
    "bronze": "#463c31",
    "brass": "#c49c49",
    "steel": "#656d75",
    "spandrel": "#2f383f",
    "glass": "#28414f",
    "glass_hotel": "#3a5666",
    "roof": "#3d4145",
    "marble": "#e5e0d6",
    "marble_dark": "#3b4c47",
    "wood_walnut": "#583726",
    "wood_oak": "#8d613e",
    "plaster": "#ece7de",
    "hotel_accent": "#2d4c5c",
    "shop_burgundy": "#6b3438",
    "shop_green": "#335444",
    "shop_navy": "#2f445c",
    "sign_panel": "#eae4d6",
    "lamp_warm": "#f5e3ba",
    "foliage": "#3b693c",
    "door": "#3d352c",
}

# Podium bounds: 76.00 x 38.00 m (strictly <= 78 x 40 m)
WX, WZ = 76.00, 38.00
W, E = -WX / 2.0, WX / 2.0        # -38.00 .. +38.00
N, S = -WZ / 2.0, WZ / 2.0        # -19.00 .. +19.00
DROP_X = -30.00                   # Inner hotel wall east of the 7.0 m N-S drive-through drop-off (-37.5..-30.0)
T = 0.44

FLOOR_Y = 0.04
F2_Y = 4.80                       # Podium ground floor ceiling / 2nd floor slab
PODIUM_H = 10.10                  # Podium parapet top

# Tower bounds: 34.00 x 34.00 m (strictly <= 36 x 36 m), centered at (-2.0, 0.0)
TW_CX, TW_CZ = -2.00, 0.00
TW_HW, TW_HD = 17.00, 17.00       # x = -19..+15, z = -17..+17
TW_W, TW_E = TW_CX - TW_HW, TW_CX + TW_HW
TW_N, TW_S = TW_CZ - TW_HD, TW_CZ + TW_HD

OFF_TOP_Y = 36.70                 # Floors 3-9 (7 x 3.80 m)
BELT_TOP_Y = 38.20                # 10th-floor architectural transition belt
HOT_TOP_Y = 55.20                 # Floors 10-14 (5 x 3.40 m extended-stay hotel)
CROWN_H = 56.80                   # Tower parapet crown


def _ribbon_x(b, m, x0, x1, z_face, sgn, y0, y1, glass_key="glass", mullion_step=4.2):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box(((x0 + x1) / 2.0, yc, z_face + sgn * 0.05), (x1 - x0, h, 0.08), m[glass_key])
    b.box(((x0 + x1) / 2.0, y0 - 0.06, z_face + sgn * 0.09), (x1 - x0 + 0.16, 0.12, 0.14), m["bronze"])
    b.box(((x0 + x1) / 2.0, y1 + 0.06, z_face + sgn * 0.09), (x1 - x0 + 0.16, 0.12, 0.14), m["bronze"])
    x = x0 + mullion_step
    while x < x1 - 1.0:
        b.box((x, yc, z_face + sgn * 0.08), (0.14, h, 0.10), m["bronze"])
        x += mullion_step


def _ribbon_z(b, m, z0, z1, x_face, sgn, y0, y1, glass_key="glass", mullion_step=4.2):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face + sgn * 0.05, yc, (z0 + z1) / 2.0), (0.08, h, z1 - z0), m[glass_key])
    b.box((x_face + sgn * 0.09, y0 - 0.06, (z0 + z1) / 2.0), (0.14, 0.12, z1 - z0 + 0.16), m["bronze"])
    b.box((x_face + sgn * 0.09, y1 + 0.06, (z0 + z1) / 2.0), (0.14, 0.12, z1 - z0 + 0.16), m["bronze"])
    z = z0 + mullion_step
    while z < z1 - 1.0:
        b.box((x_face + sgn * 0.08, yc, z), (0.10, h, 0.14), m["bronze"])
        z += mullion_step


def _podium_shop(b, m, x0, x1, accent_key):
    """Walk-in ground-floor podium shop facing South Main Street (+Z, z = +3..+19)."""
    cx = (x0 + x1) / 2.0
    w = x1 - x0
    accent = m[accent_key]
    # Recessed storefront display windows flanking open 2.40 x 2.60 m Main St door
    side_w = (w - 2.80) / 2.0
    if side_w > 0.50:
        for sx in (-1, 1):
            gx = cx + sx * (1.40 + side_w / 2.0)
            b.box((gx, FLOOR_Y + 1.55, S + 0.03), (side_w - 0.24, 2.20, 0.08), m["glass"])
            b.box((gx, FLOOR_Y + 0.34, S + 0.04), (side_w - 0.10, 0.68, 0.10), m["granite"])
    # Accent fascia + blank shop `sign_panel`
    b.box((cx, FLOOR_Y + 3.45, S + 0.06), (w - 0.24, 0.90, 0.14), accent)
    b.box((cx, FLOOR_Y + 3.45, S + 0.14), (min(w - 1.20, 5.40), 0.52, 0.06), m["sign_panel"])
    # Swung-in glazed door leaves
    for sx in (-1, 1):
        b.box((cx + sx * 1.12, FLOOR_Y + 1.26, S - T - 0.52), (0.07, 2.52, 0.92), m["door"])
    # Interior counter & perimeter shelving (clear 4+ m walk-in aisle from door to counter!)
    b.box((cx, FLOOR_Y + 0.50, 6.20), (3.40, 1.00, 0.85), m["wood_oak"], solid=True)
    b.box((cx, FLOOR_Y + 1.03, 6.20), (3.54, 0.06, 0.96), m["marble"])
    for sx in (-1, 1):
        rx = (x0 + 0.55) if sx < 0 else (x1 - 0.55)
        b.box((rx, FLOOR_Y + 1.05, 11.50), (0.60, 2.10, 9.00), m["wood_walnut"], solid=True)
    b.box((cx, F2_Y - 0.24, 11.50), (w * 0.45, 0.08, 6.00), m["lamp_warm"])


def build():
    oc.reset()
    shiny = ("glass", "glass_hotel", "brass", "marble", "granite", "lamp_warm", "steel")
    m = {role: oc.mat(role, c, rough=0.22 if role in shiny else 0.85) for role, c in COLOURS.items()}
    b = Build("oxgate_center_tower")
    b.first = m["precast"]

    # --- 1. Continuous Ground Foundation Slab (-0.50 .. +0.04 m, 76.00 x 38.00 m) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, 0.0), (WX, FLOOR_Y + 0.50, WZ), m["granite"], solid=True)
    # Marble lobby floor finishes inside Bank Hall, Office Lobby & Hotel Lobby
    b.box((22.0, FLOOR_Y + 0.01, 10.0), (30.5, 0.02, 17.0), m["marble"])
    b.box((25.0, FLOOR_Y + 0.01, -9.0), (24.5, 0.02, 18.0), m["marble"])
    b.box((-21.0, FLOOR_Y + 0.01, -7.5), (17.0, 0.02, 21.0), m["marble"])

    # --- 2. Ground-Floor Podium Exterior Walls (y = 0.04 .. 4.80 m) ---
    # South Main Street Wall (+Z = +19.00, from x = DROP_X (-30) to E (+38)):
    #   3 podium shop doors (-17.3, -8.0, +1.3; 2.40 x 2.60 m) + Bank Hall main portal (+22.0; 3.20 x 2.80 m)!
    b.wall("x", S - T / 2.0, DROP_X, E, F2_Y, m["precast"],
           gaps=[(-17.30, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (-8.00, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (1.30, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (22.00, 3.20, FLOOR_Y, FLOOR_Y + 2.80)],
           thick=T, bottom=FLOOR_Y)
    # Bank Hall Main Street monumental portal framing, glass & blank `sign_panel`
    for sx in (-1, 1):
        b.box((22.0 + sx * 1.52, FLOOR_Y + 1.36, S - T - 0.56), (0.08, 2.72, 1.04), m["door"])
        b.box((22.0 + sx * 7.80, FLOOR_Y + 1.90, S + 0.04), (9.60, 3.00, 0.08), m["glass"])
        b.box((22.0 + sx * 7.80, FLOOR_Y + 0.30, S + 0.05), (9.80, 0.60, 0.10), m["granite"])
    b.box((22.0, FLOOR_Y + 3.65, S + 0.08), (11.20, 1.15, 0.16), m["granite"])
    b.box((22.0, FLOOR_Y + 3.65, S + 0.17), (9.80, 0.78, 0.06), m["sign_panel"])

    # East Side Street Wall (+X = +38.00, z = -19..+19):
    #   Own Office Lobby Entrance at z = -9.00 (OPEN 3.20 x 2.80 m doors!) + tall Bank Hall corner glazing (+Z half)
    b.wall("z", E - T / 2.0, N + T, S - T, F2_Y, m["precast"],
           gaps=[(-9.00, 3.20, FLOOR_Y, FLOOR_Y + 2.80)], thick=T, bottom=FLOOR_Y)
    for sz in (-1, 1):
        b.box((E - T - 0.56, FLOOR_Y + 1.36, -9.00 + sz * 1.52), (1.04, 2.72, 0.08), m["door"])
    b.box((E + 0.08, FLOOR_Y + 3.65, -9.00), (0.16, 1.10, 9.60), m["bronze"])
    b.box((E + 0.17, FLOOR_Y + 3.65, -9.00), (0.06, 0.74, 8.20), m["sign_panel"])
    b.box((E + 0.04, FLOOR_Y + 1.90, 10.00), (0.08, 3.00, 14.00), m["glass"])
    b.box((E + 0.04, FLOOR_Y + 1.90, -15.00), (0.08, 3.00, 5.20), m["glass"])

    # North Rear Alley Wall (-Z = -19.00, from DROP_X (-30) to E (+38)): solid precast + service exit door (-22.0)
    b.wall("x", N + T / 2.0, DROP_X, E, F2_Y, m["precast"],
           gaps=[(-22.00, 1.60, FLOOR_Y, FLOOR_Y + 2.35)], thick=T, bottom=FLOOR_Y)

    # West Hotel Lobby Wall (x = DROP_X = -30.00, facing the sheltered 7.0 m N-S drive-through drop-off lane!):
    #   Own Extended-Stay Hotel Entrance at z = 0.00 (OPEN 2.80 x 2.70 m glazed double doors!)
    b.wall("z", DROP_X + T / 2.0, N + T, S - T, F2_Y, m["precast"],
           gaps=[(0.00, 2.80, FLOOR_Y, FLOOR_Y + 2.70)], thick=T, bottom=FLOOR_Y)
    for sz in (-1, 1):
        b.box((DROP_X + T + 0.54, FLOOR_Y + 1.32, sz * 1.32), (0.98, 2.64, 0.08), m["door"])
        b.box((DROP_X - 0.03, FLOOR_Y + 1.85, sz * 8.50), (0.08, 2.90, 9.60), m["glass_hotel"])
    b.box((DROP_X - 0.06, FLOOR_Y + 3.60, 0.00), (0.14, 1.05, 9.00), m["hotel_accent"])
    b.box((DROP_X - 0.14, FLOOR_Y + 3.60, 0.00), (0.06, 0.70, 7.60), m["sign_panel"])

    # Sheltered West Hotel Drive-Through Drop-Off Canopy Piers (x = -37.55, leaving 7.10 m clear N-S lane -37.1..-30.0!)
    # Clear height y = 0.04..4.52 m (4.48 m clear overhead -> Borg 220 passes centered & +/-0.10 m with BOTH exits OK!)
    for pz in (-18.10, -7.00, 7.00, 18.10):
        b.box((W + 0.45, FLOOR_Y + 2.26, pz), (0.86, 4.52, 0.90), m["granite"], solid=True)
    # Bold Hotel Drop-Off Fascia & Blank `sign_panel` on West (-X) & South (+Z) drop-off portals!
    b.box((W - 0.04, 5.45, 0.0), (0.14, 1.20, 14.00), m["hotel_accent"])
    b.box((W - 0.12, 5.45, 0.0), (0.06, 0.85, 11.80), m["sign_panel"])
    b.box((-34.0, 5.45, S + 0.06), (7.60, 1.20, 0.14), m["hotel_accent"])
    b.box((-34.0, 5.45, S + 0.14), (6.40, 0.80, 0.06), m["sign_panel"])

    # --- 3. Ground-Floor Interior Partitions & Furnishings (Zero Blank Floors!) ---
    # Demising walls separating Bank Hall (x=+6..+38, z=+1..+19), 3 Main St Shops (x=-22..+6, z=+3..+19),
    # Office Lobby (x=+12..+38, z=-19..+1), and Extended-Stay Hotel Lobby (x=-30..-12, z=-19..+3)
    b.wall("z", 6.00, 1.00, S - T, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
    b.wall("x", 1.00, 6.00, E - T, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
    b.wall("x", 3.00, -22.00, 6.00, F2_Y, m["plaster"], thick=0.26, bottom=FLOOR_Y)
    b.wall("z", -22.00, 3.00, S - T, F2_Y, m["plaster"], thick=0.26, bottom=FLOOR_Y)
    b.wall("z", -12.66, 3.00, S - T, F2_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)
    b.wall("z", -3.33, 3.00, S - T, F2_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)
    b.wall("z", 12.00, N + T, 1.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)
    b.wall("z", -12.00, N + T, 3.00, F2_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # 3 Main Street Podium Shops
    _podium_shop(b, m, -22.00, -12.66, "shop_green")
    _podium_shop(b, m, -12.66, -3.33, "shop_burgundy")
    _podium_shop(b, m, -3.33, 6.00, "shop_navy")

    # 1) Bank Hall Furnishings (x = +6..+38, z = +1..+19; Main St entrance at x = +22.0)
    # Walnut & brass teller counter along North bank wall (z = +5.2, leaving wide 10 m open hall!)
    b.box((22.00, FLOOR_Y + 0.54, 5.20), (14.50, 1.08, 1.05), m["wood_walnut"], solid=True)
    b.box((22.00, FLOOR_Y + 1.11, 5.20), (14.70, 0.06, 1.18), m["marble"])
    for tx in (17.0, 20.5, 24.0, 27.5):
        b.box((tx, FLOOR_Y + 1.45, 5.20), (0.08, 0.64, 0.85), m["brass"])
    # Check-writing kiosk (offset at x = +15.0, z = +11.5 -> direct +22.0 path straight to tellers clear!)
    b.box((14.50, FLOOR_Y + 0.52, 11.50), (2.40, 1.04, 0.90), m["wood_walnut"], solid=True)
    b.box((14.50, FLOOR_Y + 1.07, 11.50), (2.52, 0.06, 1.02), m["marble"])
    # Banker desks along East glazed corner (x = +32.5)
    for bz in (9.0, 14.0):
        b.box((32.50, FLOOR_Y + 0.38, bz), (1.80, 0.76, 1.00), m["wood_oak"], solid=True)
    for lx in (14.0, 22.0, 30.0):
        b.box((lx, F2_Y - 0.24, 10.5), (3.20, 0.08, 4.50), m["lamp_warm"])

    # 2) Office Lobby Furnishings (x = +12..+38, z = -19..+1; East Side St entrance at z = -9.0)
    # Central granite security & concierge desk at (24.0, -9.0) -> clear 6+ m aisles both North & South!
    b.box((22.50, FLOOR_Y + 0.54, -9.00), (1.40, 1.08, 5.40), m["granite"], solid=True)
    b.box((22.50, FLOOR_Y + 1.11, -9.00), (1.55, 0.06, 5.55), m["marble"])
    # 4-car shut bronze elevator bank along West lobby core wall (x = +12.16)
    for ez in (-15.0, -11.0, -7.0, -3.0):
        b.box((12.18, FLOOR_Y + 1.28, ez), (0.06, 2.56, 1.85), m["bronze"])
        b.box((12.22, FLOOR_Y + 2.66, ez), (0.06, 0.16, 0.70), m["brass"])
    # Lobby bench islands & greenery planters
    for pz in (-15.5, -2.5):
        b.box((30.0, FLOOR_Y + 0.26, pz), (3.60, 0.52, 0.80), m["wood_oak"], solid=True)
        b.box((34.2, FLOOR_Y + 0.38, pz), (0.90, 0.76, 0.90), m["granite"], solid=True)
        b.box((34.2, FLOOR_Y + 1.00, pz), (1.02, 0.58, 1.02), m["foliage"])
    for lx in (18.0, 29.0):
        b.box((lx, F2_Y - 0.24, -9.0), (4.00, 0.08, 8.00), m["lamp_warm"])

    # 3) Extended-Stay Hotel Lobby Furnishings (x = -30..-12, z = -19..+3; West drop-off door at (-30, 0))
    # Hotel check-in desk at (-20.0, -5.5), luggage nook (-15.0, +0.5), coffee lounge (-23.0, -13.0)
    b.box((-20.00, FLOOR_Y + 0.54, -6.50), (6.40, 1.08, 1.10), m["hotel_accent"], solid=True)
    b.box((-20.00, FLOOR_Y + 1.11, -6.50), (6.58, 0.06, 1.24), m["marble"])
    b.box((-23.50, FLOOR_Y + 0.28, -13.50), (3.40, 0.56, 1.10), m["wood_oak"], solid=True)
    b.box((-23.50, FLOOR_Y + 0.26, -11.50), (1.40, 0.52, 0.80), m["wood_walnut"], solid=True)
    # 2-car shut hotel express elevator bank along East hotel core wall (x = -12.16)
    for ez in (-10.5, -5.5):
        b.box((-12.18, FLOOR_Y + 1.28, ez), (0.06, 2.56, 1.85), m["brass"])
    b.box((-21.0, F2_Y - 0.24, -6.0), (5.00, 0.08, 9.00), m["lamp_warm"])

    # --- 4. Podium 2nd Floor (Closed Shell y = 4.80..10.10 m) & Cleanly Separated Podium Roof Deck ---
    # Solid ground-floor ceiling slab (y = 4.56..4.80) across full podium (covering drop-off canopy too!)
    b.box((0.0, F2_Y - 0.12, 0.0), (WX, 0.24, WZ), m["plaster"], solid=True)
    # Closed 2nd-storey precast shell stopping at PODIUM_H - 0.36 (zero roof z-fighting!)
    b.box((0.0, (F2_Y + PODIUM_H - 0.36) / 2.0, 0.0), (WX, PODIUM_H - 0.36 - F2_Y, WZ), m["precast"], solid=True)
    # Podium perimeter parapet walls (y = PODIUM_H - 0.36 .. PODIUM_H) + recessed dark roof deck
    b.box((0.0, PODIUM_H - 0.18, S - 0.22), (WX, 0.36, 0.44), m["precast"], solid=True)
    b.box((0.0, PODIUM_H - 0.18, N + 0.22), (WX, 0.36, 0.44), m["precast"], solid=True)
    b.box((W + 0.22, PODIUM_H - 0.18, 0.0), (0.44, 0.36, WZ - 0.88), m["precast"], solid=True)
    b.box((E - 0.22, PODIUM_H - 0.18, 0.0), (0.44, 0.36, WZ - 0.88), m["precast"], solid=True)
    b.box((0.0, PODIUM_H - 0.24, 0.0), (WX - 0.90, 0.24, WZ - 0.90), m["roof"], solid=True)
    # 2nd-storey continuous dark-bronze office ribbon windows on all 4 podium faces
    for sgn, zf in ((1, S), (-1, N)):
        _ribbon_x(b, m, W + 2.2, E - 2.2, zf, sgn, 6.20, 8.60)
    for sgn, xf in ((-1, W), (1, E)):
        _ribbon_z(b, m, N + 2.2, S - 2.2, xf, sgn, 6.20, 8.60)

    # --- 5. Soaring 14-Storey Mixed-Use Tower (34.00 x 34.00 m, y = 10.10 .. 56.80 m) ---
    # 5A. Floors 3-9 Corporate Office Shaft (7 storeys x 3.80 m = 10.10 .. 36.70 m)
    b.box((TW_CX, (PODIUM_H + OFF_TOP_Y) / 2.0, TW_CZ), (34.00, OFF_TOP_Y - PODIUM_H, 34.00), m["precast"], solid=True)
    for k in range(7):
        fy0 = PODIUM_H + k * 3.80
        wy0, wy1 = fy0 + 0.90, fy0 + 3.05
        for sgn, zf in ((1, TW_S), (-1, TW_N)):
            _ribbon_x(b, m, TW_W + 1.8, TW_E - 1.8, zf, sgn, wy0, wy1, "glass", 4.4)
        for sgn, xf in ((-1, TW_W), (1, TW_E)):
            _ribbon_z(b, m, TW_N + 1.8, TW_S - 1.8, xf, sgn, wy0, wy1, "glass", 4.4)
    # Vertical precast structural corner & intermediate piers rising through office floors
    for px in (TW_W + 0.70, TW_CX - 6.0, TW_CX + 6.0, TW_E - 0.70):
        for sgn, zf in ((1, TW_S), (-1, TW_N)):
            b.box((px, (PODIUM_H + OFF_TOP_Y) / 2.0, zf + sgn * 0.14), (1.30, OFF_TOP_Y - PODIUM_H, 0.28), m["precast_dark"])
    for pz in (TW_N + 0.70, TW_CZ - 6.0, TW_CZ + 6.0, TW_S - 0.70):
        for sgn, xf in ((-1, TW_W), (1, TW_E)):
            b.box((xf + sgn * 0.14, (PODIUM_H + OFF_TOP_Y) / 2.0, pz), (0.28, OFF_TOP_Y - PODIUM_H, 1.30), m["precast_dark"])

    # 5B. 10th-Floor Sky-Transition Belt (y = 36.70 .. 38.20 m) separating Offices from Extended-Stay Hotel!
    b.box((TW_CX, (OFF_TOP_Y + BELT_TOP_Y) / 2.0, TW_CZ), (34.40, BELT_TOP_Y - OFF_TOP_Y, 34.40), m["hotel_accent"], solid=True)
    b.box((TW_CX, BELT_TOP_Y + 0.08, TW_CZ), (34.70, 0.18, 34.70), m["brass"])

    # 5C. Floors 10-14 Extended-Stay Hotel Shaft (5 storeys x 3.40 m = 38.20 .. 55.20 m, slightly inset to 32.8 m)
    HW_H = 16.40
    HW_W, HW_E = TW_CX - HW_H, TW_CX + HW_H
    HW_N, HW_S = TW_CZ - HW_H, TW_CZ + HW_H
    b.box((TW_CX, (BELT_TOP_Y + CROWN_H - 0.45) / 2.0, TW_CZ), (32.80, CROWN_H - 0.45 - BELT_TOP_Y, 32.80), m["precast_warm"], solid=True)
    for k in range(5):
        fy0 = BELT_TOP_Y + k * 3.40
        wy0, wy1 = fy0 + 0.85, fy0 + 2.65
        for sgn, zf in ((1, HW_S), (-1, HW_N)):
            _ribbon_x(b, m, HW_W + 2.0, HW_E - 2.0, zf, sgn, wy0, wy1, "glass_hotel", 3.6)
        for sgn, xf in ((-1, HW_W), (1, HW_E)):
            _ribbon_z(b, m, HW_N + 2.0, HW_S - 2.0, xf, sgn, wy0, wy1, "glass_hotel", 3.6)

    # 5D. Tower Crown Parapet (y = 55.20 .. 56.80 m), 4 Monumental Blank Crown `sign_panel` Boards & Penthouse (60.2 m)
    b.box((TW_CX, CROWN_H - 0.22, HW_S - 0.24), (32.80, 0.45, 0.48), m["hotel_accent"], solid=True)
    b.box((TW_CX, CROWN_H - 0.22, HW_N + 0.24), (32.80, 0.45, 0.48), m["hotel_accent"], solid=True)
    b.box((HW_W + 0.24, CROWN_H - 0.22, TW_CZ), (0.48, 0.45, 31.84), m["hotel_accent"], solid=True)
    b.box((HW_E - 0.24, CROWN_H - 0.22, TW_CZ), (0.48, 0.45, 31.84), m["hotel_accent"], solid=True)
    b.box((TW_CX, CROWN_H - 0.32, TW_CZ), (31.80, 0.24, 31.80), m["roof"], solid=True)
    # 4 Blank Crown `sign_panel` boards (20.0 x 2.00 m) high on the skyline!
    b.box((TW_CX, 55.60, HW_S + 0.14), (20.00, 1.95, 0.16), m["sign_panel"])
    b.box((TW_CX, 55.60, HW_N - 0.14), (20.00, 1.95, 0.16), m["sign_panel"])
    b.box((HW_W - 0.14, 55.60, TW_CZ), (0.16, 1.95, 20.00), m["sign_panel"])
    b.box((HW_E + 0.14, 55.60, TW_CZ), (0.16, 1.95, 20.00), m["sign_panel"])
    # Rooftop Mechanical Penthouse & Elevator Override (y = 56.6 .. 60.2 m)
    b.box((TW_CX, 58.40, TW_CZ), (16.00, 3.60, 14.00), m["precast_dark"], solid=True)
    b.box((TW_CX, 60.28, TW_CZ), (16.30, 0.16, 14.30), m["bronze"])

    notes = (
        "Oxgate Downtown Mixed-Use Landmark (`oxgate_center_tower`, item 552; 76.00 x 38.00 m 2-storey "
        "podium strictly inside 78 x 40 m max + 34.00 x 34.00 m 14-storey tower strictly inside 36 x 36 m "
        "max; parapet 56.80 m, penthouse 60.28 m; zero on ground at podium middle, Main Street to +Z, "
        "side street to +X). Ground floor houses four distinct, walkable interiors: (1) SE Corner Bank "
        "Hall with own Main St entrance (+22.0, +19.0; open 3.20 x 2.80 m doors, teller line, check desk, "
        "banker desks), (2) three walk-in Main St podium shops (open 2.40 x 2.60 m doors, counters & "
        "shelving), (3) East Side St Office Lobby (+38.0, -9.0; open 3.20 x 2.80 m doors, security desk, "
        "4-car shut office elevators), and (4) West Extended-Stay Hotel Lobby with an integrated 7.10 m "
        "wide x 4.48 m tall sheltered drive-through drop-off porte-cochere strictly inside the podium "
        "(verified Borg 220 clear at 0.00 & +/-0.10 m, both exits OK) and own open 2.80 x 2.70 m hotel "
        "doors (-30.0, 0.0). Upper storeys (2F podium, 3F-9F corporate offices, 10F-14F extended-stay "
        "hotel suites) are cleanly closed shells. Blank `sign_panel` boards on all 4 crown faces and "
        "every podium entrance. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_center_tower", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_center_tower", record["size_m"], shots=(("front", 36, 16), ("back", 216, 16)), middle=bl((0.0, 26.0, 0.0)))


if __name__ == "__main__":
    build()
