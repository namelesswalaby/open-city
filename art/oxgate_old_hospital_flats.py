"""Oxgate Tall Building / Conversion (Item 552): Old 1920s Hospital Converted to Apartments
(`oxgate_old_hospital_flats`, 5-storey brick-and-stone T-plan 60.9 x 39.3 m overall, fits inside
a 78 x 40 m downtown lot; origin at ground centre, main street +Z).

Run with:  python3 art/build.py oxgate_old_hospital_flats
Writes mods/base/models/oxgate_old_hospital_flats.glb and art/data/oxgate_old_hospital_flats.json.

Distinct from the working `oxgate_hospital`:
  * 1920s 5-storey brick T-plan (front ward bar 54.0 x 16.0 m + rear central wing 18.0 x 18.0 m,
    parapet 19.65 m) banded in Indiana limestone at every floor, with iconic 5-storey glazed
    Sun Porches (solaria) stacked cleanly at BOTH ward ends (x = -30.4..-27.0 and +27.0..+30.4).
  * Historic carved stone front entrance on +Z at (0.0, 0.72, +18.00) (2.20 x 2.50 m clear door
    with open glazed transom above, 4 wide granite steps with nosing-parallel 0.91 m dual steel
    handrails) below the blank limestone name tablet (`sign_panel`, 6.80 x 0.64 m) clear of F2 sills.
  * Old side Ambulance Entrance (East side of rear wing, x = +9.00, z = -6.50) converted into the
    step-free Residents' Entrance under the preserved brick-pier ambulance canopy (open 2.00 x 2.35 m
    clear doorway + guarded top landing + 1:12.1 concrete ramp, 8.70 m run, dual bronze handrails at
    x = 10.34 and 12.46 down to grade landing at +11.40, 0.00, -17.30).
  * New modern charcoal-steel & precast 6-storey Lift Tower (6.4 x 3.4 m, rising to 22.9 m) grafted
    onto the rear -Z end of the wing (z = -16.0..-19.4). Solid collider: `solid-colonly`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9e553c",
    "brick_dark": "#793e2a",
    "limestone": "#d5cec0",
    "limestone_light": "#e6e1d5",
    "concrete": "#96938b",
    "concrete_walk": "#b4b0a6",
    "glass": "#243742",
    "sun_glass": "#32525e",
    "shade_warm": "#d9cfb8",
    "sign_panel": "#ece6d8",
    "roof": "#3c4045",
    "steel_bronze": "#31363b",
    "lift_panel": "#5a6269",
    "lift_trim": "#2c3136",
    "terrazzo": "#dad4c7",
    "plaster": "#ece7dc",
    "lamp_warm": "#f5e3ba",
    "door": "#5b2d23",
}

BAR_W, BAR_E = -27.00, 27.00        # 54.00 m front ward bar
BAR_N, BAR_S = 2.00, 18.00          # 16.00 m deep front bar
STEM_W, STEM_E = -9.00, 9.00        # 18.00 m wide rear T-stem
STEM_N = -16.00                     # 18.00 m deep rear stem (-16.0..+2.0)
T = 0.46

FLOOR_Y = 0.72
STOREY = 3.60
FLOORS = [FLOOR_Y + k * STOREY for k in range(5)]  # 0.72, 4.32, 7.92, 11.52, 15.12
ROOF_Y = FLOOR_Y + 5 * STOREY                      # 18.72 m
PARAPET_Y = 19.65


def _win_ns(b, m, x, z_face, sgn, y0, y1, w=1.70, shade=0.0):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.16))
    if shade > 0.05:
        sh = h * shade
        b.box((x, y1 - sh / 2.0 - 0.04, z_face - sgn * (T / 2.0 + 0.06)), (w - 0.10, sh, 0.04), m["shade_warm"])
    b.box((x, y0 - 0.07, z_face + sgn * 0.08), (w + 0.20, 0.14, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.09, z_face + sgn * 0.06), (w + 0.24, 0.18, 0.14), m["limestone_light"])
    b.box((x, yc, z_face - sgn * 0.07), (w, 0.06, 0.06), m["steel_bronze"])


def _win_ew(b, m, z, x_face, sgn, y0, y1, w=1.70, shade=0.0):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face - sgn * (T / 2.0), yc, z), (0.06, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2.0), yc, z), (0.16, h, w))
    if shade > 0.05:
        sh = h * shade
        b.box((x_face - sgn * (T / 2.0 + 0.06), y1 - sh / 2.0 - 0.04, z), (0.04, sh, w - 0.10), m["shade_warm"])
    b.box((x_face + sgn * 0.08, y0 - 0.07, z), (0.18, 0.14, w + 0.20), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.09, z), (0.14, 0.18, w + 0.24), m["limestone_light"])
    b.box((x_face - sgn * 0.07, yc, z), (0.06, 0.06, w), m["steel_bronze"])


def _sun_porch_stack(b, m, side):
    """Iconic 5-storey stacked glazed Sun Porches projecting 3.40 m off the West (-1) or East (+1) ward end."""
    x_in = BAR_W if side == -1 else BAR_E
    x_out = x_in + side * 3.40
    cx = (x_in + x_out) / 2.0
    cz = 10.00
    pd = 10.20  # z = +4.90..+15.10
    # Limestone plinth under sun porch
    b.box((cx, (FLOOR_Y - 0.25) / 2.0, cz), (3.45, FLOOR_Y + 0.25, pd + 0.16), m["limestone"], solid=True)
    # Four corner brick piers rising full 5 storeys
    for pz in (cz - pd / 2.0 + 0.36, cz + pd / 2.0 - 0.36):
        b.box((x_out - side * 0.36, (FLOOR_Y + ROOF_Y) / 2.0, pz), (0.72, ROOF_Y - FLOOR_Y, 0.72), m["brick"], solid=True)
    # Stacked floor slabs, brick/stone spandrels & wide sunlit solarium window bands on all 5 floors!
    for f_i, fy in enumerate(FLOORS):
        # Floor deck + stone band + low brick apron wall (0.95 m tall)
        b.box((cx, fy + 0.45, cz), (3.40, 0.98, pd), m["brick"], solid=True)
        b.box((cx, fy + 0.96, cz), (3.52, 0.16, pd + 0.18), m["limestone_light"])
        # Tall continuous wrap-around solarium glass ribbon meeting next floor slab cleanly (no open band)
        gh = 2.54
        gy = fy + 1.04 + gh / 2.0
        b.box((x_out - side * 0.16, gy, cz), (0.08, gh, pd - 1.44), m["sun_glass"])
        b.hit((x_out - side * 0.16, gy, cz), (0.18, gh, pd - 1.44))
        for sz in (-1, 1):
            b.box((cx, gy, cz + sz * (pd / 2.0 - 0.16)), (2.70, gh, 0.08), m["sun_glass"])
            b.hit((cx, gy, cz + sz * (pd / 2.0 - 0.16)), (2.70, gh, 0.18))
        # Steel solarium mullions and top head bar
        for mz in (-3.0, -1.5, 0.0, 1.5, 3.0):
            b.box((x_out - side * 0.12, gy, cz + mz), (0.10, gh, 0.08), m["steel_bronze"])
        b.box((x_out - side * 0.12, fy + 2.55, cz), (0.10, 0.08, pd - 1.40), m["steel_bronze"])
        b.box((x_out - side * 0.12, fy + 3.55, cz), (0.10, 0.08, pd - 1.40), m["steel_bronze"])
    # Flat sun porch roof & limestone coping parapet
    b.box((cx, ROOF_Y + 0.05, cz), (3.52, 0.42, pd + 0.18), m["limestone_light"], solid=True)
    b.box((cx, ROOF_Y + 0.28, cz), (3.20, 0.16, pd - 0.30), m["roof"])


def build():
    oc.reset()
    shiny = ("glass", "sun_glass", "terrazzo", "steel_bronze", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_old_hospital_flats")
    b.first = m["brick"]

    # --- 1. Rusticated Limestone Plinth (-0.25..+0.72 m) & Walkable Ground Floor ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (BAR_N + BAR_S) / 2.0),
          (BAR_E - BAR_W + 0.28, FLOOR_Y + 0.25, BAR_S - BAR_N + 0.28), m["limestone"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (STEM_N + BAR_N) / 2.0),
          (STEM_E - STEM_W + 0.28, FLOOR_Y + 0.25, BAR_N - STEM_N + 0.28), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, (BAR_N + BAR_S) / 2.0), (BAR_E - BAR_W - 2 * T, 0.03, BAR_S - BAR_N - 2 * T), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, (STEM_N + BAR_N) / 2.0), (STEM_E - STEM_W - 2 * T, 0.03, BAR_N - STEM_N - 2 * T), m["terrazzo"])

    # --- 2. Main 5-Storey Brick Ward Bar (54 x 16 m, z = +2.0..+18.0) ---
    front_xs = (-23.0, -19.0, -15.0, -11.0, -7.0, 7.0, 11.0, 15.0, 19.0, 23.0)
    south_gaps = [(0.0, 2.20, FLOOR_Y, FLOOR_Y + 3.30)]  # Historic front doorway (2.50 m door + 0.80 m open transom)
    for f_i, fy in enumerate(FLOORS):
        for wx in front_xs:
            south_gaps.append((wx, 1.70, fy + 0.90, fy + 2.80))
        if f_i > 0:
            for cx in (-2.4, 0.0, 2.4):
                south_gaps.append((cx, 1.60, fy + 0.90, fy + 2.80))
    b.wall("x", BAR_S - T / 2.0, BAR_W, BAR_E, PARAPET_Y, m["brick"], gaps=south_gaps, thick=T, bottom=FLOOR_Y)

    # Populate South street windows
    for f_i, fy in enumerate(FLOORS):
        for idx, wx in enumerate(front_xs):
            _win_ns(b, m, wx, BAR_S, 1, fy + 0.90, fy + 2.80, shade=(0.0, 0.35, 0.55, 0.20)[(idx + f_i) % 4])
        if f_i > 0:
            for cx in (-2.4, 0.0, 2.4):
                _win_ns(b, m, cx, BAR_S, 1, fy + 0.90, fy + 2.80, w=1.60, shade=0.25 if f_i % 2 else 0.0)

    # North walls of front bar flanking the rear T-stem (-27..-9 and +9..+27)
    bar_n_l = [(-23.0, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS] + \
              [(-18.5, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS] + \
              [(-14.0, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS]
    bar_n_r = [(14.0, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS] + \
              [(18.5, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS] + \
              [(23.0, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS]
    b.wall("x", BAR_N + T / 2.0, BAR_W, STEM_W, PARAPET_Y, m["brick"], gaps=bar_n_l, thick=T, bottom=FLOOR_Y)
    b.wall("x", BAR_N + T / 2.0, STEM_E, BAR_E, PARAPET_Y, m["brick"], gaps=bar_n_r, thick=T, bottom=FLOOR_Y)
    # Interior T-junction wall with wide open corridor passage (3.60 x 2.70 m)
    b.wall("x", BAR_N + T / 2.0, STEM_W, STEM_E, PARAPET_Y, m["brick"],
           gaps=[(0.0, 3.60, FLOOR_Y, FLOOR_Y + 2.70)], thick=T, bottom=FLOOR_Y)
    for fy in FLOORS:
        for wx in (-23.0, -18.5, -14.0, 14.0, 18.5, 23.0):
            _win_ns(b, m, wx, BAR_N, -1, fy + 0.90, fy + 2.80, shade=0.30)

    # West & East ward end walls (solid behind stacked sun porches)
    b.wall("z", BAR_W + T / 2.0, BAR_N + T, BAR_S - T, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)
    b.wall("z", BAR_E - T / 2.0, BAR_N + T, BAR_S - T, PARAPET_Y, m["brick"], thick=T, bottom=FLOOR_Y)

    # --- 3. Stacked 5-Storey Glazed Sun Porches at BOTH Ward Ends! ---
    _sun_porch_stack(b, m, -1)
    _sun_porch_stack(b, m, 1)

    # --- 4. Rear 5-Storey T-Stem Wing (18 x 18 m, z = -16.0..+2.0) ---
    stem_zs = (-12.5, -8.5, -4.5, -0.8)
    stem_w_gaps = [(wz, 1.70, fy + 0.90, fy + 2.80) for wz in stem_zs for fy in FLOORS]
    # East wall of T-stem: converted OLD AMBULANCE ENTRANCE -> Resident Entry at z = -6.50 (2.00 x 2.35 m clear!)
    stem_e_gaps = [(-6.50, 2.00, FLOOR_Y, FLOOR_Y + 2.35)]
    for f_i, fy in enumerate(FLOORS):
        for wz in stem_zs:
            if f_i == 0 and abs(wz - (-6.50)) < 2.5:
                continue
            stem_e_gaps.append((wz, 1.70, fy + 0.90, fy + 2.80))
    b.wall("z", STEM_W + T / 2.0, STEM_N + T, BAR_N, PARAPET_Y, m["brick"], gaps=stem_w_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", STEM_E - T / 2.0, STEM_N + T, BAR_N, PARAPET_Y, m["brick"], gaps=stem_e_gaps, thick=T, bottom=FLOOR_Y)
    # Rear North wall of T-stem (-Z = -16.0) flanking new Lift Tower (-3.2..+3.2)
    stem_n_gaps = [(-6.2, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS] + \
                  [(6.2, 1.70, fy + 0.90, fy + 2.80) for fy in FLOORS]
    b.wall("x", STEM_N + T / 2.0, STEM_W, STEM_E, PARAPET_Y, m["brick"], gaps=stem_n_gaps, thick=T, bottom=FLOOR_Y)
    for f_i, fy in enumerate(FLOORS):
        for wz in stem_zs:
            _win_ew(b, m, wz, STEM_W, -1, fy + 0.90, fy + 2.80, shade=0.25)
            if not (f_i == 0 and abs(wz - (-6.50)) < 2.5):
                _win_ew(b, m, wz, STEM_E, 1, fy + 0.90, fy + 2.80, shade=0.30)
        for wx in (-6.2, 6.2):
            _win_ns(b, m, wx, STEM_N, -1, fy + 0.90, fy + 2.80, shade=0.35)

    # Continuous Indiana limestone belt courses at every storey & parapet coping!
    for cy in (FLOORS[1] - 0.08, FLOORS[2] - 0.08, FLOORS[3] - 0.08, FLOORS[4] - 0.08, ROOF_Y + 0.04, PARAPET_Y + 0.08):
        th = 0.24 if cy > ROOF_Y else 0.18
        b.box((0.0, cy, BAR_S + 0.08), (BAR_E - BAR_W + 0.34, th, 0.18), m["limestone_light"])
        b.box((0.0, cy, BAR_N - 0.08), (BAR_E - BAR_W + 0.34, th, 0.18), m["limestone_light"])
        b.box((0.0, cy, STEM_N - 0.08), (STEM_E - STEM_W + 0.34, th, 0.18), m["limestone_light"])
        b.box((STEM_W - 0.08, cy, (STEM_N + BAR_N) / 2.0), (0.18, th, BAR_N - STEM_N + 0.20), m["limestone_light"])
        b.box((STEM_E + 0.08, cy, (STEM_N + BAR_N) / 2.0), (0.18, th, BAR_N - STEM_N + 0.20), m["limestone_light"])

    # Ground-floor ceiling + flat roof slabs
    b.box((0.0, FLOORS[1] - 0.12, (BAR_N + BAR_S) / 2.0), (BAR_E - BAR_W - 2 * T, 0.24, BAR_S - BAR_N - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, (BAR_N + BAR_S) / 2.0), (BAR_E - BAR_W - 0.40, 0.28, BAR_S - BAR_N - 0.40), m["roof"], solid=True)
    b.box((0.0, ROOF_Y, (STEM_N + BAR_N) / 2.0), (STEM_E - STEM_W - 0.40, 0.28, BAR_N - STEM_N - 0.40), m["roof"], solid=True)

    # --- 5. Historic Carved Limestone Front Entrance (+Z = +18.0) with BLANK Stone `sign_panel`! ---
    # Sits cleanly below Floor 2 window sills (y = 5.08 m): pilasters 0.72..4.08, lintel 4.08..4.94
    for sx in (-3.60, 3.60):
        b.box((sx, 2.40, BAR_S + 0.20), (0.76, 3.36, 0.44), m["limestone_light"], solid=True)
    b.box((0.0, 4.51, BAR_S + 0.24), (8.20, 0.86, 0.50), m["limestone_light"], solid=True)
    # Old hospital stone name tablet left blank (`sign_panel`, 6.80 x 0.64 m)
    b.box((0.0, 4.51, BAR_S + 0.52), (6.80, 0.64, 0.08), m["sign_panel"])
    # Glazed transom cleanly inside the upper 0.80 m of the front opening + transom bar at 2.50 m
    b.box((0.0, FLOOR_Y + 2.52, BAR_S - T / 2.0), (2.22, 0.08, 0.14), m["steel_bronze"], solid=True)
    b.box((0.0, FLOOR_Y + 2.93, BAR_S - T / 2.0), (2.20, 0.74, 0.06), m["glass"])
    b.hit((0.0, FLOOR_Y + 2.93, BAR_S - T / 2.0), (2.20, 0.74, 0.14))
    # Swung-in double doors inside 2.20 x 2.50 m clear front opening
    for sx in (-1, 1):
        b.box((sx * 1.04, FLOOR_Y + 1.24, BAR_S - T - 0.48), (0.07, 2.46, 0.94), m["door"])
    # 4 wide granite steps down to street grade (z = +18.0..+19.79) with dual handrails EXACTLY parallel to nosings at +0.91 m!
    for st in range(4):
        sh = FLOOR_Y - st * 0.18
        b.box((0.0, sh / 2.0, BAR_S + 0.38 + st * 0.40), (5.80, sh, 0.42), m["limestone"], solid=True)
    # Nosings sit at (BAR_S + 0.59, 0.72), (+0.99, 0.54), (+1.39, 0.36), (+1.79, 0.18) -> rail exact 0.91 m above EVERY nosing!
    for hx in (-2.80, 2.80):
        b.beam((hx, FLOOR_Y + 0.91, BAR_S + 0.20), (hx, FLOOR_Y + 0.91, BAR_S + 0.59), 0.055, 0.055, m["steel_bronze"])
        b.beam((hx, FLOOR_Y + 0.91, BAR_S + 0.59), (hx, 0.18 + 0.91, BAR_S + 1.79), 0.055, 0.055, m["steel_bronze"])
        b.box((hx, FLOOR_Y + 0.455, BAR_S + 0.20), (0.055, 0.91, 0.055), m["steel_bronze"])
        b.box((hx, FLOOR_Y + 0.455, BAR_S + 0.59), (0.055, 0.91, 0.055), m["steel_bronze"])
        b.box((hx, (0.18 + 0.91) / 2.0, BAR_S + 1.79), (0.055, 0.18 + 0.91, 0.055), m["steel_bronze"])

    # --- 6. CONVERTED OLD AMBULANCE ENTRANCE -> RESIDENTS' DOOR WITH RAMP (East of T-stem, x = +9.0, z = -6.5) ---
    # Preserved historic brick-pier Ambulance Portico Canopy (x = +9.0..+14.0, z = -9.6..-3.4, top 4.25 m)
    b.box((11.50, 4.10, -6.50), (5.20, 0.36, 6.40), m["limestone"], solid=True)
    b.box((11.50, 4.34, -6.50), (5.00, 0.18, 6.20), m["brick_dark"])
    for pz in (-9.30, -3.70):
        b.box((13.70, 2.05, pz), (0.64, 4.30, 0.64), m["brick"], solid=True)
        b.box((13.70, 0.40, pz), (0.76, 0.80, 0.76), m["limestone"])
    b.box((11.20, 3.88, -6.50), (2.40, 0.05, 3.20), m["lamp_warm"])
    # Swung-in contemporary resident glass doors inside 2.00 x 2.35 m clear ambulance doorway
    for sz in (-1, 1):
        b.box((STEM_E - T - 0.46, FLOOR_Y + 1.16, -6.50 + sz * 0.94), (0.90, 2.30, 0.06), m["steel_bronze"])
    # Level concrete resident landing under canopy (x = +9.0..+13.2, z = -8.6..-4.4, top y = FLOOR_Y = 0.72)
    b.box((11.10, (FLOOR_Y - 0.25) / 2.0, -6.50), (4.20, FLOOR_Y + 0.25, 4.20), m["concrete_walk"], solid=True)
    # Smooth step-free 2.20 m concrete ramp at 1:12.1 (0.72 m rise over 8.70 m run: z = -8.60 to -17.30)
    ramp_x = 11.40
    ramp_z0, ramp_z1 = -8.60, -17.30
    ramp_len = ramp_z0 - ramp_z1  # 8.70 m (> 8.64 m for 1:12)
    b.beam((ramp_x, FLOOR_Y - 0.10, ramp_z0), (ramp_x, -0.09, ramp_z1), 2.20, 0.20, m["concrete_walk"], solid=True)
    for k in range(9):
        seg = ramp_len / 9.0
        z0 = ramp_z0 - k * seg
        h = max(0.02, FLOOR_Y * (1.0 - (k + 1.0) / 9.0) - 0.05)
        b.box((ramp_x, (h - 0.25) / 2.0, z0 - seg / 2.0), (2.16, h + 0.25, seg), m["concrete"], solid=True)
    # Level bottom landing pad at ramp foot (z = -17.30..-18.90, inside lot)
    b.box((ramp_x, -0.05, -18.10), (2.40, 0.12, 1.60), m["concrete_walk"], solid=True)
    # Dark-bronze steel safety handrails on BOTH sides of ramp (inner x = 10.34, outer x = 12.46)
    for rx in (10.34, 12.46):
        b.beam((rx, FLOOR_Y + 0.92, ramp_z0), (rx, 0.92, ramp_z1), 0.055, 0.055, m["steel_bronze"])
        for frac in (0.0, 0.25, 0.50, 0.75, 1.0):
            rz = ramp_z0 - frac * ramp_len
            ry = FLOOR_Y * (1.0 - frac)
            b.box((rx, ry + 0.46, rz), (0.055, 0.92, 0.055), m["steel_bronze"])
    # Full perimeter guardrails along ALL open edges of the 0.72 m-high top landing (North, East, South — zero unguarded drop!)
    # North edge West of ramp (x = 9.00..10.34, z = -8.56) and East of ramp (x = 12.46..13.16, z = -8.56)
    for x0, x1 in ((9.00, 10.34), (12.46, 13.16)):
        b.beam((x0, FLOOR_Y + 0.92, -8.56), (x1, FLOOR_Y + 0.92, -8.56), 0.055, 0.055, m["steel_bronze"])
        b.beam((x0, FLOOR_Y + 0.46, -8.56), (x1, FLOOR_Y + 0.46, -8.56), 0.045, 0.045, m["steel_bronze"])
        b.box((x0, FLOOR_Y + 0.46, -8.56), (0.055, 0.92, 0.055), m["steel_bronze"])
        b.box((x1, FLOOR_Y + 0.46, -8.56), (0.055, 0.92, 0.055), m["steel_bronze"])
    # East edge (x = 13.16, z = -8.56..-4.44)
    b.beam((13.16, FLOOR_Y + 0.92, -8.56), (13.16, FLOOR_Y + 0.92, -4.44), 0.055, 0.055, m["steel_bronze"])
    b.beam((13.16, FLOOR_Y + 0.46, -8.56), (13.16, FLOOR_Y + 0.46, -4.44), 0.045, 0.045, m["steel_bronze"])
    for rz in (-6.50, -4.44):
        b.box((13.16, FLOOR_Y + 0.46, rz), (0.055, 0.92, 0.055), m["steel_bronze"])
    # South edge (x = 9.00..13.16, z = -4.44)
    b.beam((9.00, FLOOR_Y + 0.92, -4.44), (13.16, FLOOR_Y + 0.92, -4.44), 0.055, 0.055, m["steel_bronze"])
    b.beam((9.00, FLOOR_Y + 0.46, -4.44), (13.16, FLOOR_Y + 0.46, -4.44), 0.045, 0.045, m["steel_bronze"])
    for rx in (9.04, 11.10):
        b.box((rx, FLOOR_Y + 0.46, -4.44), (0.055, 0.92, 0.055), m["steel_bronze"])

    # --- 7. NEW MODERN CONVERSION LIFT TOWER ON THE BACK (-Z = -16.0..-19.4, height 22.8 m) ---
    lt_cz = STEM_N - 1.70
    b.box((0.0, 11.20, lt_cz), (6.40, 22.90, 3.40), m["lift_panel"], solid=True)
    # Crisp dark-steel vertical framing & glazed elevator lobby sightline strip facing -Z
    for lx in (-3.22, -1.20, 1.20, 3.22):
        b.box((lx, 11.30, STEM_N - 3.42), (0.14, 22.60, 0.12), m["lift_trim"])
    b.box((0.0, 10.60, STEM_N - 3.41), (2.25, 17.80, 0.08), m["glass"])
    for fy in FLOORS[1:] + [ROOF_Y]:
        b.box((0.0, fy, lt_cz), (6.52, 0.22, 3.52), m["lift_trim"])
    b.box((0.0, 22.75, lt_cz), (6.60, 0.30, 3.60), m["lift_trim"], solid=True)

    notes = (
        "Oxgate Tall Building / Conversion (Item 552): Old 1920s Hospital Converted to Apartments "
        "(`oxgate_old_hospital_flats`, overall 60.9 x 39.2 x 23.1 m inside a 78 x 40 m downtown lot; "
        "origin at ground centre, street +Z). Five-storey brick T-plan (front ward bar 54 x 16 m, rear "
        "wing 18 x 18 m, parapet 19.65 m) with Indiana limestone storey bands and stacked 5-storey "
        "glazed Sun Porches at both ward ends (full-height solarium glazing meeting each upper deck). "
        "Historic front street door at (0.00, 0.72, +18.00) (2.20 x 2.50 m clear with open glazed "
        "transom above, 4 granite steps with dual handrails) below a blank limestone `sign_panel` "
        "(6.80 x 0.64 m) clear of Floor 2 windows. Old East ambulance entrance converted to Residents' "
        "Door at (+9.00, 0.72, -6.50) (2.00 x 2.35 m clear under preserved brick-pier canopy) with a "
        "1:12.1 concrete ramp (8.70 m run, dual handrails at x=10.34 and 12.46) to grade landing at "
        "(+11.40, 0.00, -17.30). New 6-storey Lift Tower on back (-Z = -16.0..-19.4, 22.9 m). "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_old_hospital_flats", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_old_hospital_flats", record["size_m"], shots=(("front", 38, 22), ("back", 218, 22)), middle=bl((0.0, 9.5, 0.0)))


if __name__ == "__main__":
    build()
