"""Oxgate Adaptive Reuse Landmark: County Home Flats (`oxgate_county_home_flats`, item 552;
1890s county poor farm brick H-plan building converted into ~40 apartments, 70.00 x 40.00 m walls,
three storeys + raised limestone basement + central cupola + deep front porch + cut-in East wing
balconies + modern galvanized fire stairs at both wings' North ends).

Run with:  python3 art/build.py oxgate_county_home_flats
Writes mods/base/models/oxgate_county_home_flats.glb and art/data/oxgate_county_home_flats.json.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front faces +Z, zero on
ground at middle of the 70 x 40 m H-plan):
  * H-Plan massing: West Wing (-35..-19 x -20..+20, intact 1890s brick), East Wing (+19..+35 x
    -20..+20, modern apartment balconies cut into 2nd & 3rd storeys), Central Bar (-19..+19 x
    -11..+11) framing a deep 4.6 m timber front porch (+Z) and open rear farm-yard courtyard (-Z,
    where the apartment car park sits on the site).
  * Raised rusticated limestone basement (y = -0.50..+1.08 m) with recessed cellar windows; 3 brick
    storeys above (y = 1.08..11.88 m), steep dark-slate hipped roofs (15.60 m), and a classic
    painted timber & verdigris-copper central cupola (22.60 m).
  * Walkable 1st-floor Central Common Room & Mailboxes (38 x 22 m, floor y = 1.08 m): entered via
    broad 6-step (0.18 m risers) limestone stairs on BOTH the deep front porch (+Z) and rear yard
    (-Z) through the kept original arched oak double doors (2.40 x 2.80 m front, 2.20 x 2.60 m
    rear). Features a 40-box brass apartment mailbox bank, bulletin board, resident lounge sofas,
    reading tables, brick hearth fireplace, and kitchenette; upper storeys & apartment wings are
    cleanly closed shells.
  * Modern galvanized-steel exterior fire stairs bolted cleanly onto the North (-Z) ends of BOTH
    wings (x = -27.0 & +27.0, z = -20.0..-22.0), plus a blank heritage `sign_panel` (6.80 x 0.72 m)
    on the front porch frieze. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_old": "#874234",
    "brick_dark": "#642f24",
    "limestone": "#cfc8ba",
    "limestone_dark": "#a69f92",
    "slate_roof": "#3a4046",
    "copper_patina": "#5c8c7a",
    "trim_cream": "#e5dfd0",
    "sash_green": "#2b4236",
    "glass": "#273945",
    "steel_galv": "#8e969e",
    "steel_dark": "#3c4248",
    "balcony_deck": "#767a7e",
    "wood_oak": "#7c4e2e",
    "wood_dark": "#472c1c",
    "plaster": "#ece6d9",
    "brass": "#c8a146",
    "sofa_blue": "#395266",
    "rug_crimson": "#732d2e",
    "sign_panel": "#e6e0d2",
    "lamp_warm": "#f5e3ba",
    "door": "#4c2f1d",
}

WX, WZ = 70.00, 40.00
W, E = -35.00, 35.00
N, S = -20.00, 20.00
WW_E = -19.00                     # West wing (-35..-19 = 16 m wide)
EW_W = 19.00                      # East wing (+19..+35 = 16 m wide)
CN, CS = -11.00, 11.00            # Central bar (-19..+19, z = -11..+11 = 38 x 22 m)
T = 0.46

BASE_Y = 1.08                     # Raised 1st-floor level above half-sunk basement (6 x 0.18 m steps!)
F2_Y = 4.88                       # 2nd floor level (3.80 m tall common room)
F3_Y = 8.38                       # 3rd floor level (3.50 m)
EAVE_Y = 11.88                    # Roof eave cornice (3.50 m)
RIDGE_Y = 15.60                   # Hipped slate roof ridge


def _victorian_win_x(b, m, x, z_face, sgn, y0, h=2.10, w=1.40):
    yc = y0 + h / 2.0
    b.box((x, yc, z_face + sgn * 0.04), (w, h, 0.08), m["glass"])
    b.box((x, yc, z_face + sgn * 0.06), (w + 0.14, 0.08, 0.08), m["sash_green"])
    b.box((x, yc, z_face + sgn * 0.06), (0.08, h, 0.08), m["sash_green"])
    b.box((x, y0 - 0.10, z_face + sgn * 0.09), (w + 0.30, 0.16, 0.18), m["limestone"])
    b.box((x, y0 + h + 0.14, z_face + sgn * 0.09), (w + 0.32, 0.24, 0.18), m["limestone"])


def _victorian_win_z(b, m, z, x_face, sgn, y0, h=2.10, w=1.40):
    yc = y0 + h / 2.0
    b.box((x_face + sgn * 0.04, yc, z), (0.08, h, w), m["glass"])
    b.box((x_face + sgn * 0.06, yc, z), (0.08, 0.08, w + 0.14), m["sash_green"])
    b.box((x_face + sgn * 0.06, yc, z), (0.08, h, 0.08), m["sash_green"])
    b.box((x_face + sgn * 0.09, y0 - 0.10, z), (0.18, 0.16, w + 0.30), m["limestone"])
    b.box((x_face + sgn * 0.09, y0 + h + 0.14, z), (0.18, 0.24, w + 0.32), m["limestone"])


def _basement_win_x(b, m, x, z_face, sgn):
    b.box((x, 0.56, z_face + sgn * 0.04), (1.35, 0.56, 0.08), m["glass"])
    b.box((x, 0.88, z_face + sgn * 0.07), (1.55, 0.12, 0.14), m["limestone_dark"])


def _basement_win_z(b, m, z, x_face, sgn):
    b.box((x_face + sgn * 0.04, 0.56, z), (0.08, 0.56, 1.35), m["glass"])
    b.box((x_face + sgn * 0.07, 0.88, z), (0.14, 0.12, 1.55), m["limestone_dark"])


def _cut_balcony_z(b, m, z_c, x_face, sgn, floor_y):
    """Modern apartment balcony cut into the East Wing (+X) on 2nd or 3rd floor."""
    # Recessed dark balcony alcove & glass patio door + cantilevered steel-railed deck
    b.box((x_face + sgn * 0.06, floor_y + 1.25, z_c), (0.10, 2.30, 3.40), m["glass"])
    b.box((x_face + sgn * 0.70, floor_y + 0.08, z_c), (1.30, 0.16, 3.80), m["balcony_deck"], solid=True)
    # Modern charcoal steel safety rail (front + 2 sides + balusters)
    rx = x_face + sgn * 1.30
    b.box((rx, floor_y + 1.08, z_c), (0.07, 0.07, 3.80), m["steel_dark"])
    b.box((rx, floor_y + 0.58, z_c), (0.04, 0.96, 3.60), m["steel_dark"])
    for sz in (-1, 1):
        b.box((x_face + sgn * 0.68, floor_y + 1.08, z_c + sz * 1.86), (1.28, 0.07, 0.07), m["steel_dark"])
        b.box((rx, floor_y + 0.58, z_c + sz * 1.86), (0.08, 1.02, 0.08), m["steel_dark"])


def _cut_balcony_x(b, m, x_c, z_face, sgn, floor_y):
    """Modern apartment balcony cut into the East Wing South (+Z) facade on 2nd or 3rd floor."""
    b.box((x_c, floor_y + 1.25, z_face + sgn * 0.06), (3.40, 2.30, 0.10), m["glass"])
    b.box((x_c, floor_y + 0.08, z_face + sgn * 0.70), (3.80, 0.16, 1.30), m["balcony_deck"], solid=True)
    rz = z_face + sgn * 1.30
    b.box((x_c, floor_y + 1.08, rz), (3.80, 0.07, 0.07), m["steel_dark"])
    b.box((x_c, floor_y + 0.58, rz), (3.60, 0.96, 0.04), m["steel_dark"])
    for sx in (-1, 1):
        b.box((x_c + sx * 1.86, floor_y + 1.08, z_face + sgn * 0.68), (0.07, 0.07, 1.28), m["steel_dark"])
        b.box((x_c + sx * 1.86, floor_y + 0.58, rz), (0.08, 1.02, 0.08), m["steel_dark"])


def _fire_stair_north(b, m, cx):
    """Modern galvanized-steel exterior egress fire stair bolted onto a wing's North (-Z = -20.0) end."""
    z0 = N                          # -20.00
    z_out = N - 1.95                # projects 1.95 m cleanly on rear yard side
    zm = (z0 + z_out) / 2.0
    # 4 vertical galvanized corner steel columns from ground (0.0) to 3rd-floor landing rail (9.6 m)
    for sx in (-1, 1):
        for zc in (z0 - 0.14, z_out + 0.10):
            b.box((cx + sx * 2.50, 4.90, zc), (0.14, 9.80, 0.14), m["steel_galv"], solid=True)
    # 3 floor landings (1F 1.08, 2F 4.88, 3F 8.38 m) + steel safety rails + steel fire-exit doors
    for fy in (BASE_Y, F2_Y, F3_Y):
        b.box((cx, fy - 0.06, zm), (5.10, 0.12, 1.95), m["steel_galv"], solid=True)
        b.box((cx, fy + 1.02, z_out + 0.08), (5.10, 0.08, 0.08), m["steel_galv"])
        b.box((cx, fy + 0.52, z_out + 0.08), (5.00, 0.06, 0.06), m["steel_galv"])
        # Fire exit door in brick end wall
        b.box((cx - 1.20, fy + 1.15, z0 - 0.04), (1.10, 2.25, 0.08), m["steel_dark"])
    # Stepped exterior diagonal stair flights connecting 0->1F->2F->3F!
    for y_lo, y_hi, dir_x in ((0.0, BASE_Y, 1), (BASE_Y, F2_Y, -1), (F2_Y, F3_Y, 1)):
        steps = 6 if (y_hi - y_lo) < 2.0 else 10
        for k in range(steps):
            u = (k + 0.5) / steps
            sx = cx + dir_x * (-1.90 + u * 3.80)
            sy = y_lo + u * (y_hi - y_lo)
            b.box((sx, sy, z_out + 0.55), (0.36, 0.10, 0.90), m["steel_galv"])


def _hip_roof(b, m, cx, cz, w, d, y0, y1):
    """Clean stepped 4-tier Victorian dark-slate hipped roof (zero z-fighting, crisp silhouette)."""
    tiers = 5
    dh = (y1 - y0) / tiers
    for k in range(tiers):
        frac = k / float(tiers)
        tw = max(1.6, w * (1.0 - frac * 0.72))
        td = max(1.6, d * (1.0 - frac * 0.72))
        # Keep ridge elongated along longer axis
        if w > d:
            tw = max(w - d * frac * 0.72, 2.4)
        else:
            td = max(d - w * frac * 0.72, 2.4)
        b.box((cx, y0 + (k + 0.5) * dh, cz), (tw, dh + 0.01, td), m["slate_roof"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp_warm", "steel_galv")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_county_home_flats")
    b.first = m["brick_old"]

    # --- 1. Half-Sunk Rusticated Limestone Basement Plinth (-0.50 .. +1.08 m) Across Full H-Plan ---
    # West Wing (-35..-19 x -20..+20), East Wing (+19..+35 x -20..+20), Central Bar (-19..+19 x -11..+11)
    b.box((-27.0, (BASE_Y - 0.50) / 2.0, 0.0), (16.00, BASE_Y + 0.50, 40.00), m["limestone"], solid=True)
    b.box((27.0, (BASE_Y - 0.50) / 2.0, 0.0), (16.00, BASE_Y + 0.50, 40.00), m["limestone"], solid=True)
    b.box((0.0, (BASE_Y - 0.50) / 2.0, 0.0), (38.00, BASE_Y + 0.50, 22.00), m["limestone"], solid=True)
    # Limestone water-table belt course at y = BASE_Y (1.08 m)
    b.box((-27.0, BASE_Y - 0.06, 0.0), (16.24, 0.16, 40.24), m["limestone_dark"])
    b.box((27.0, BASE_Y - 0.06, 0.0), (16.24, 0.16, 40.24), m["limestone_dark"])
    b.box((0.0, BASE_Y - 0.06, 0.0), (38.00, 0.16, 22.24), m["limestone_dark"])

    # --- 2. Flanking 3-Storey Brick Apartment Wings (West Intact 1890s, East with Cut-In Balconies!) ---
    # Both wings are cleanly sealed residential shells (~40 flats across 3 storeys + central upper bars)
    for cx, is_east in ((-27.0, False), (27.0, True)):
        b.box((cx, (BASE_Y + EAVE_Y) / 2.0, 0.0), (16.00, EAVE_Y - BASE_Y, 40.00), m["brick_old"], solid=True)
        # Bracketed Victorian cream cornice eaves & hipped dark-slate roof
        b.box((cx, EAVE_Y + 0.12, 0.0), (16.80, 0.28, 40.80), m["trim_cream"])
        _hip_roof(b, m, cx, 0.0, 16.70, 40.70, EAVE_Y + 0.24, RIDGE_Y)

        # Outer long walls (West -35.0 or East +35.0) & courtyard inner walls (-19.0 or +19.0)
        outer_x = E if is_east else W
        sgn_out = 1 if is_east else -1
        for wz in (-16.0, -10.5, -5.0, 5.0, 10.5, 16.0):
            _basement_win_z(b, m, wz, outer_x, sgn_out)
            # 1st floor classic 1890s tall arched sash windows
            _victorian_win_z(b, m, wz, outer_x, sgn_out, BASE_Y + 0.80, 2.25)
            # 2nd & 3rd floor: West wing keeps historic windows; East wing gets modern CUT-IN BALCONIES on middle bays!
            if is_east and wz in (-10.5, 0.0, 10.5, -5.0, 5.0) and abs(wz) in (5.0, 10.5):
                if wz in (-10.5, 10.5):
                    _cut_balcony_z(b, m, wz, outer_x, sgn_out, F2_Y)
                    _cut_balcony_z(b, m, wz, outer_x, sgn_out, F3_Y)
                else:
                    _victorian_win_z(b, m, wz, outer_x, sgn_out, F2_Y + 0.70, 2.00)
                    _victorian_win_z(b, m, wz, outer_x, sgn_out, F3_Y + 0.70, 1.95)
            else:
                _victorian_win_z(b, m, wz, outer_x, sgn_out, F2_Y + 0.70, 2.00)
                _victorian_win_z(b, m, wz, outer_x, sgn_out, F3_Y + 0.70, 1.95)
        if is_east:
            # Central East-wing balcony stack at z = 0.0 (3 balcony stacks x 2 floors = 6 East balconies + 2 South!)
            _cut_balcony_z(b, m, 0.0, outer_x, sgn_out, F2_Y)
            _cut_balcony_z(b, m, 0.0, outer_x, sgn_out, F3_Y)
        else:
            _basement_win_z(b, m, 0.0, outer_x, sgn_out)
            _victorian_win_z(b, m, 0.0, outer_x, sgn_out, BASE_Y + 0.80, 2.25)
            _victorian_win_z(b, m, 0.0, outer_x, sgn_out, F2_Y + 0.70, 2.00)
            _victorian_win_z(b, m, 0.0, outer_x, sgn_out, F3_Y + 0.70, 1.95)

        # South Front End (+Z = +20.0) of each wing
        for dx in (-4.2, 0.0, 4.2):
            _basement_win_x(b, m, cx + dx, S, 1)
            _victorian_win_x(b, m, cx + dx, S, 1, BASE_Y + 0.80, 2.25)
        if is_east:
            # Cut-in South balconies on East Wing 2F & 3F!
            _cut_balcony_x(b, m, cx, S, 1, F2_Y)
            _cut_balcony_x(b, m, cx, S, 1, F3_Y)
            for dx in (-4.8, 4.8):
                _victorian_win_x(b, m, cx + dx, S, 1, F2_Y + 0.70, 2.00)
                _victorian_win_x(b, m, cx + dx, S, 1, F3_Y + 0.70, 1.95)
        else:
            for dx in (-4.2, 0.0, 4.2):
                _victorian_win_x(b, m, cx + dx, S, 1, F2_Y + 0.70, 2.00)
                _victorian_win_x(b, m, cx + dx, S, 1, F3_Y + 0.70, 1.95)

        # North Rear End (-Z = -20.0): NEW MODERN GALVANIZED EXTERIOR FIRE STAIRS AT BOTH WINGS' ENDS!
        _fire_stair_north(b, m, cx)
        for dx in (-5.2, 5.2):
            _victorian_win_x(b, m, cx + dx, N, -1, BASE_Y + 0.80, 2.25)
            _victorian_win_x(b, m, cx + dx, N, -1, F2_Y + 0.70, 2.00)
            _victorian_win_x(b, m, cx + dx, N, -1, F3_Y + 0.70, 1.95)

        # Courtyard-facing inner walls of wings (z = +/-15.5)
        inner_x = EW_W if is_east else WW_E
        sgn_in = -1 if is_east else 1
        for wz in (-15.5, 15.5):
            _victorian_win_z(b, m, wz, inner_x, sgn_in, BASE_Y + 0.80, 2.25)
            _victorian_win_z(b, m, wz, inner_x, sgn_in, F2_Y + 0.70, 2.00)
            _victorian_win_z(b, m, wz, inner_x, sgn_in, F3_Y + 0.70, 1.95)

    # --- 3. Central Bar (-19..+19, z = -11..+11): Walkable Common Room & Mailboxes (1F) + Closed 2F/3F ---
    # 1st-Floor Common Room Exterior South (+Z = +11) & North (-Z = -11) Walls with KEPT ORIGINAL DOORS!
    # South Main Entry: OPEN 2.40 x 2.80 m arched oak double doors (0.0, +11.0)
    b.wall("x", CS - T / 2.0, WW_E, EW_W, F2_Y, m["brick_old"],
           gaps=[(0.0, 2.40, BASE_Y, BASE_Y + 2.80)], thick=T, bottom=BASE_Y)
    # North Rear Car-Park / Farm-Yard Entry: OPEN 2.20 x 2.60 m oak double doors (0.0, -11.0)
    b.wall("x", CN + T / 2.0, WW_E, EW_W, F2_Y, m["brick_old"],
           gaps=[(0.0, 2.20, BASE_Y, BASE_Y + 2.60)], thick=T, bottom=BASE_Y)
    # Swung-in historic paneled oak doors inside South & North portals + limestone arched door hoods
    for sx in (-1, 1):
        b.box((sx * 1.12, BASE_Y + 1.36, CS - T - 0.56), (0.08, 2.72, 1.00), m["door"])
        b.box((sx * 1.02, BASE_Y + 1.26, CN + T + 0.52), (0.08, 2.52, 0.92), m["door"])
    b.box((0.0, BASE_Y + 2.98, CS + 0.10), (3.10, 0.34, 0.22), m["limestone"])
    b.box((0.0, BASE_Y + 2.78, CN - 0.10), (2.90, 0.32, 0.22), m["limestone"])
    # Tall 1st-floor Common Room windows flanking both front & rear portals
    for wx in (-14.0, -9.5, -5.0, 5.0, 9.5, 14.0):
        _victorian_win_x(b, m, wx, CS, 1, BASE_Y + 0.80, 2.25)
        _victorian_win_x(b, m, wx, CN, -1, BASE_Y + 0.80, 2.25)
        _basement_win_x(b, m, wx, CS, 1)
        _basement_win_x(b, m, wx, CN, -1)

    # Solid 2nd-floor ceiling slab over Common Room (inset cleanly inside brick walls — zero exterior hairline!) + Closed 2F/3F Shell
    b.box((0.0, F2_Y - 0.12, 0.0), (37.20, 0.24, 21.10), m["plaster"], solid=True)
    b.box((0.0, (F2_Y + EAVE_Y) / 2.0, 0.0), (38.00, EAVE_Y - F2_Y, 22.00), m["brick_old"], solid=True)
    for wx in (-14.0, -9.5, -5.0, 0.0, 5.0, 9.5, 14.0):
        for sgn, zf in ((1, CS), (-1, CN)):
            _victorian_win_x(b, m, wx, zf, sgn, F2_Y + 0.70, 2.00)
            _victorian_win_x(b, m, wx, zf, sgn, F3_Y + 0.70, 1.95)
    # Central Bar cornice eaves & hipped dark-slate roof
    b.box((0.0, EAVE_Y + 0.12, 0.0), (38.60, 0.28, 22.80), m["trim_cream"])
    _hip_roof(b, m, 0.0, 0.0, 38.60, 22.70, EAVE_Y + 0.24, RIDGE_Y)

    # --- 4. Deep Heritage 1890s Front Porch (+Z, x = -8.5..+8.5, z = +11.0..+15.6) & Front/Rear Entry Steps ---
    # Deep porch raised masonry & timber deck (top flush at y = BASE_Y = 1.08 m!)
    b.box((0.0, BASE_Y / 2.0, 13.30), (17.00, BASE_Y, 4.60), m["limestone"], solid=True)
    # Porch timber roof overhang (y = 4.60..5.20 m) + low pediment gable + BLANK heritage `sign_panel` (6.80 x 0.72 m)!
    b.box((0.0, 4.78, 13.30), (17.40, 0.36, 5.00), m["trim_cream"], solid=True)
    b.box((0.0, 5.30, 13.30), (16.40, 0.72, 4.40), m["slate_roof"], solid=True)
    b.box((0.0, 4.78, 15.84), (6.80, 0.72, 0.10), m["sign_panel"])
    # 6 Tall Victorian cream porch columns (leaving wide 5.0 m central entry clear at x = -2.5..+2.5!)
    for px in (-8.10, -5.30, -2.50, 2.50, 5.30, 8.10):
        b.box((px, BASE_Y + 1.76, 15.32), (0.36, 3.52, 0.36), m["trim_cream"], solid=True)
    # Porch guardrails flanking the central 4.40 m entry stair opening (x = -8.1..-2.3 & +2.3..+8.1)
    for sx in (-1, 1):
        b.box((sx * 5.20, BASE_Y + 0.92, 15.32), (5.40, 0.08, 0.10), m["trim_cream"], solid=True)
        b.box((sx * 5.20, BASE_Y + 0.48, 15.32), (5.20, 0.72, 0.06), m["trim_cream"])
        b.box((sx * 8.10, BASE_Y + 0.92, 13.20), (0.10, 0.08, 4.20), m["trim_cream"], solid=True)
    # 6 Broad Limestone Front Porch Steps (uniform 0.18 m risers, 0.34 m deep, 4.40 m wide, z = +15.60..+17.64!)
    for st in range(6):
        sy = (st + 1) * 0.18
        sz = 17.47 - st * 0.34
        b.box((0.0, sy / 2.0, sz), (4.40, sy, 0.36), m["limestone"], solid=True)
    # Rear North Yard Entry Landing (-11.0..-12.6, top at 1.08 m) + 6 Broad Limestone Steps down to Car Park Yard!
    b.box((0.0, BASE_Y / 2.0, -11.80), (4.60, BASE_Y, 1.60), m["limestone"], solid=True)
    for st in range(6):
        sy = (st + 1) * 0.18
        sz = -14.47 + st * 0.34
        b.box((0.0, sy / 2.0, sz), (4.20, sy, 0.36), m["limestone"], solid=True)

    # --- 5. Iconic 1890s Central Victorian Cupola / Belvedere (y = 15.40 .. 22.60 m) ---
    b.box((0.0, 16.30, 0.0), (5.60, 1.80, 5.60), m["brick_old"], solid=True)
    b.box((0.0, 18.40, 0.0), (4.60, 2.40, 4.60), m["trim_cream"], solid=True)
    # Tall arched lantern glazing on all 4 sides of the cupola
    for sgn in (-1, 1):
        b.box((0.0, 18.45, sgn * 2.34), (2.60, 1.55, 0.08), m["glass"])
        b.box((sgn * 2.34, 18.45, 0.0), (0.08, 1.55, 2.60), m["glass"])
    b.box((0.0, 19.72, 0.0), (5.20, 0.24, 5.20), m["trim_cream"])
    # Verdigris-copper stepped pyramidal cupola dome & wrought-iron weathervane finial
    b.box((0.0, 20.30, 0.0), (4.20, 0.90, 4.20), m["copper_patina"], solid=True)
    b.box((0.0, 21.10, 0.0), (2.60, 0.80, 2.60), m["copper_patina"], solid=True)
    b.box((0.0, 21.75, 0.0), (1.10, 0.55, 1.10), m["copper_patina"], solid=True)
    b.box((0.0, 22.35, 0.0), (0.14, 0.80, 0.14), m["steel_dark"])

    # --- 6. Walkable 1st-Floor Central Common Room & 40-Apartment Mailboxes (x = -19..+19, z = -11..+11) ---
    b.box((0.0, BASE_Y + 0.012, 0.0), (37.40, 0.024, 21.00), m["wood_oak"])
    # Crimson runner rug down the clear 5.4 m central hall connecting Front & Rear doors
    b.box((0.0, BASE_Y + 0.024, 0.0), (3.40, 0.012, 18.00), m["rug_crimson"])
    # 40-Apartment Brushed-Brass Gang Mailbox Bank & Oak Parcel Shelf (West-South alcove, x = -11.5..-4.5, z = +6.8)
    b.box((-8.00, BASE_Y + 1.15, 7.20), (6.80, 2.30, 0.55), m["wood_dark"], solid=True)
    b.box((-8.00, BASE_Y + 1.38, 6.90), (6.20, 1.15, 0.08), m["brass"])
    b.box((-8.00, BASE_Y + 0.65, 6.72), (6.40, 0.08, 0.45), m["wood_oak"])
    # Resident Bulletin Board & Community Notice Case opposite mailboxes (x = +8.0, z = +7.2)
    b.box((8.00, BASE_Y + 1.35, 7.20), (4.20, 1.40, 0.24), m["wood_dark"], solid=True)
    b.box((8.00, BASE_Y + 1.35, 7.05), (3.80, 1.10, 0.06), m["sign_panel"])
    # Resident Common Room Lounge (East side x = +6..+16, z = -6..+3): Brick Hearth Fireplace + Sofas + Coffee Table
    b.box((18.40, BASE_Y + 1.40, -1.50), (0.85, 2.80, 3.60), m["brick_dark"], solid=True)
    b.box((17.85, BASE_Y + 1.65, -1.50), (0.35, 0.16, 3.80), m["wood_dark"])
    b.box((11.50, BASE_Y + 0.42, -1.50), (1.10, 0.84, 3.60), m["sofa_blue"], solid=True)
    b.box((14.20, BASE_Y + 0.28, -1.50), (1.00, 0.56, 2.20), m["wood_oak"], solid=True)
    # West Reading / Puzzle Tables & Community Coffee Kitchenette Counter (x = -16..-7, z = -8..+1)
    for tz in (-5.5, 0.5):
        b.box((-11.50, BASE_Y + 0.39, tz), (2.20, 0.78, 1.20), m["wood_oak"], solid=True)
    b.box((-18.20, BASE_Y + 0.48, -3.00), (0.95, 0.96, 6.40), m["trim_cream"], solid=True)
    b.box((-18.20, BASE_Y + 0.99, -3.00), (1.05, 0.06, 6.50), m["limestone"])
    # Shut Corridor Doors into West & East Ground-Floor Apartment Wings (x = +/-18.90, z = +4.5)
    for sx in (-1, 1):
        b.box((sx * 18.88, BASE_Y + 1.25, 4.50), (0.10, 2.50, 1.80), m["door"])
    # Warm Common Room Ceiling Lights
    for lx in (-10.0, 0.0, 10.0):
        for lz in (-5.0, 4.0):
            b.box((lx, F2_Y - 0.24, lz), (2.40, 0.08, 2.40), m["lamp_warm"])

    notes = (
        "Oxgate County Home Flats (`oxgate_county_home_flats`, item 552; converted 1890s brick county "
        "poor farm H-plan apartment home, 70.00 x 40.00 m walls, three storeys + raised 1.08 m "
        "rusticated limestone basement + central cupola at 22.60 m; zero on ground at middle, front "
        "to +Z). West Wing (-35..-19) preserves its historic 1890s red-brick facades; East Wing "
        "(+19..+35) shows adaptive reuse with 8 modern steel-railed apartment balconies cut into 2F & "
        "3F; modern galvanized-steel exterior fire stairs bolt cleanly onto both wings' North (-Z) "
        "ends (x = +/-27.0, z = -20.0..-22.0). Central bar (-19..+19, z = -11..+11) frames a deep "
        "4.60 m timber front porch (+Z, blank 6.80 x 0.72 m `sign_panel`) and open North courtyard "
        "facing the former farm yard/car park. Broad 6-step (0.18 m risers) limestone stairs on both "
        "front and rear lead through the kept original oak double doors (2.40 x 2.80 m front, "
        "2.20 x 2.60 m rear) into a walkable Central Common Room & 40-box brass Mailbox Hall with "
        "resident lounge, hearth fireplace, reading tables, and kitchenette; upper storeys & apartment "
        "wings (~40 flats) are cleanly closed shells. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_county_home_flats", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_county_home_flats", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)), middle=bl((0.0, 8.5, 0.0)))


if __name__ == "__main__":
    build()
