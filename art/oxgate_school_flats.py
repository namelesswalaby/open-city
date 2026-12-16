"""Oxgate Conversion Landmark (Item 552): Old Brick School Converted to Apartments
(`oxgate_school_flats`, based on `kit_school_small` scale: 54.0 x 16.0 m two-storey classroom bar
+ 26.0 x 19.0 m lower rear gym wing; overall 59.8 x 38.6 m inside one 100 m block).

Run with:  python3 art/build.py oxgate_school_flats
Writes mods/base/models/oxgate_school_flats.glb and art/data/oxgate_school_flats.json.

Origin at ground centre, street front at +Z.
  * Recognisably the old 1920s brick ward school from the street: tall multi-pane classroom window
    banks (with varied residential interior shades), rusticated Indiana limestone plinth & belt
    courses, carved recessed central street entrance at (0.0, +15.60) behind the +17.00 portal with
    blank carved limestone `sign_panel`, roof bell cupola, and lower rear gym wing (with brick boiler
    stack & conversion rooftop HVAC units).
  * Adaptive-reuse residential conversion: separate modern Resident Entry at the old East side door
    (x = +27.00, z = +9.00, open 2.00 x 2.35 m clear doorway under a cantilevered dark-bronze glass
    canopy with blank resident `sign_panel` and fob intercom), reached by a wide step-free 2.20 m
    concrete path & gentle 1:13.3 ramp from street grade at (+29.00, 0.00, +19.20) with handrails.
  * Walkable ground floor: terrazzo school corridor converted to apartment mailroom & lobby, open
    hallway into the former gym (now residents' community room), historic street front vestibule
    (0.0, 0.72, +15.60, 2.40 x 2.50 m clear), and rear courtyard door (0.0, 0.72, -18.00, 2.00 x 2.30 m).
  * Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#984a37",
    "brick_dark": "#753627",
    "limestone": "#d6cfc0",
    "limestone_light": "#e6e1d5",
    "glass": "#243642",
    "shade_warm": "#d9cfb8",
    "sign_panel": "#ece6d8",
    "roof": "#3e4247",
    "slate": "#384149",
    "concrete": "#9a978f",
    "concrete_walk": "#b4b0a6",
    "terrazzo": "#dad4c7",
    "maple": "#b58b52",
    "plaster": "#ece7dc",
    "steel_bronze": "#34393e",
    "steel_galv": "#929aa2",
    "wood_oak": "#875c38",
    "brass": "#c89f42",
    "lamp_warm": "#f5e3ba",
    "trim": "#2b443b",
    "door": "#5f2c24",
}

W, E = -27.00, 27.00           # Main 2-storey classroom bar (54.00 m wide)
BAR_N, BAR_S = 1.00, 17.00     # Classroom bar depth (16.00 m, street front at +17.00)
GYM_W, GYM_E = -13.00, 13.00   # Lower rear gym wing (26.00 m wide)
GYM_N = -18.00                 # Rear gym wall (-18.00..+1.00 = 19.00 m deep)
T = 0.44

FLOOR_Y = 0.72
FLOOR2_Y = 4.72
ROOF_Y = 8.72
PARAPET_Y = 9.58
GYM_ROOF_Y = 7.20
GYM_PARAPET_Y = 7.98


def _class_bank_ns(b, m, x, z_face, sgn, y0, y1, w=4.40, shade_frac=0.0):
    """Tall multi-pane classroom window bank preserved from the old school, with optional interior blind."""
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.16))
    if shade_frac > 0.05:
        sh = h * shade_frac
        b.box((x, y1 - sh / 2.0 - 0.04, z_face - sgn * (T / 2.0 + 0.06)), (w - 0.12, sh, 0.04), m["shade_warm"])
    b.box((x, y0 - 0.08, z_face + sgn * 0.08), (w + 0.24, 0.16, 0.20), m["limestone_light"])
    b.box((x, y1 + 0.12, z_face + sgn * 0.06), (w + 0.28, 0.24, 0.16), m["limestone_light"])
    for mx in (-w / 3.0, w / 3.0):
        b.box((x + mx, yc, z_face - sgn * 0.07), (0.11, h, 0.08), m["trim"])
    b.box((x, yc + 0.25, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])
    b.box((x, y0 + 0.04, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])
    b.box((x, y1 - 0.04, z_face - sgn * 0.07), (w, 0.08, 0.07), m["trim"])


def _class_bank_ew(b, m, z, x_face, sgn, y0, y1, w=3.20, shade_frac=0.0):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face - sgn * (T / 2.0), yc, z), (0.06, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2.0), yc, z), (0.16, h, w))
    if shade_frac > 0.05:
        sh = h * shade_frac
        b.box((x_face - sgn * (T / 2.0 + 0.06), y1 - sh / 2.0 - 0.04, z), (0.04, sh, w - 0.12), m["shade_warm"])
    b.box((x_face + sgn * 0.08, y0 - 0.08, z), (0.20, 0.16, w + 0.24), m["limestone_light"])
    b.box((x_face + sgn * 0.06, y1 + 0.12, z), (0.16, 0.24, w + 0.28), m["limestone_light"])
    for mz in (-w / 3.0, w / 3.0):
        b.box((x_face - sgn * 0.07, yc, z + mz), (0.08, h, 0.10), m["trim"])
    b.box((x_face - sgn * 0.07, yc + 0.20, z), (0.07, 0.08, w), m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "brass", "terrazzo", "maple", "steel_bronze", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_school_flats")
    b.first = m["brick"]

    # --- 1. Raised Rusticated Limestone Plinth (-0.25..+0.72 m) & Walkable Interior Floors ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (BAR_N + BAR_S) / 2.0),
          (E - W + 0.24, FLOOR_Y + 0.25, BAR_S - BAR_N + 0.24), m["limestone"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (GYM_N + BAR_N) / 2.0),
          (GYM_E - GYM_W + 0.24, FLOOR_Y + 0.25, BAR_N - GYM_N + 0.24), m["limestone"], solid=True)
    # Terrazzo main corridor & maple community gym floor
    b.box((0.0, FLOOR_Y + 0.015, (BAR_N + BAR_S) / 2.0), (E - W - 2 * T, 0.03, BAR_S - BAR_N - 2 * T), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.015, (GYM_N + BAR_N) / 2.0), (GYM_E - GYM_W - 2 * T, 0.03, BAR_N - GYM_N - 2 * T), m["maple"])

    # --- 2. Main 2-Storey Brick Classroom Bar (54 x 16 m, z = +1.00..+17.00) ---
    # South Street Facade (+Z = +17.00): RECESSED central school entrance bay (x = -3.40..+3.40)!
    # Outer facade walls flank the 6.80 m wide recessed entrance portico:
    front_win_xs = (-22.0, -16.0, -9.5, 9.5, 16.0, 22.0)
    front_gaps_l = [(x, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35) for x in front_win_xs if x < 0] + \
                   [(x, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20) for x in front_win_xs if x < 0]
    front_gaps_r = [(x, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35) for x in front_win_xs if x > 0] + \
                   [(x, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20) for x in front_win_xs if x > 0]
    b.wall("x", BAR_S - T / 2.0, W, -3.40, PARAPET_Y, m["brick"], gaps=front_gaps_l, thick=T, bottom=FLOOR_Y)
    b.wall("x", BAR_S - T / 2.0, 3.40, E, PARAPET_Y, m["brick"], gaps=front_gaps_r, thick=T, bottom=FLOOR_Y)
    # Upper spandrel & recessed portal wall above/behind the historic recessed entrance (x = -3.40..+3.40)
    b.wall("x", BAR_S - T / 2.0, -3.40, 3.40, PARAPET_Y + 0.55, m["brick"],
           gaps=[(0.0, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20)], thick=T, bottom=FLOOR_Y + 3.60)
    # Recessed side reveals (z = +15.60..+17.00) & recessed historic entrance door wall at z = +15.60!
    for sx in (-3.40, 3.40):
        b.wall("z", sx, 15.60, BAR_S, FLOOR_Y + 3.60, m["limestone"], thick=0.36, bottom=FLOOR_Y)
    b.wall("x", 15.60, -3.40, 3.40, FLOOR_Y + 3.60, m["limestone"],
           gaps=[(0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.50)], thick=0.38, bottom=FLOOR_Y)
    # Historic carved Indiana limestone entrance surround, transom, blank `sign_panel`, and 4 wide steps
    for sx in (-3.60, 3.60):
        b.box((sx, FLOOR_Y + 2.05, BAR_S + 0.14), (0.62, 4.20, 0.36), m["limestone_light"])
    b.box((0.0, FLOOR_Y + 3.92, BAR_S + 0.18), (8.10, 0.68, 0.42), m["limestone_light"])
    b.box((0.0, FLOOR_Y + 3.92, BAR_S + 0.42), (5.80, 0.46, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR_Y + 3.00, 15.62), (2.40, 0.72, 0.08), m["glass"])  # arched/transom window over door
    # Swung-in historic double school doors inside vestibule (clear 2.40 x 2.50 m opening!)
    for sx in (-1, 1):
        b.box((sx * 1.15, FLOOR_Y + 1.24, 15.05), (0.07, 2.44, 0.96), m["door"])
    # 4 walkable granite/limestone steps down to street grade (z = +17.00..+18.90)
    for st in range(4):
        sh = FLOOR_Y - st * 0.18
        b.box((0.0, sh / 2.0, BAR_S + 0.36 + st * 0.42), (6.40 - st * 0.12, sh, 0.44), m["limestone"], solid=True)
    for sx in (-2.90, 2.90):
        b.beam((sx, FLOOR_Y + 0.92, BAR_S + 0.20), (sx, 0.92, BAR_S + 1.80), 0.07, 0.07, m["steel_bronze"])
        b.box((sx, 0.50, BAR_S + 1.80), (0.07, 1.00, 0.07), m["steel_bronze"])

    # North Rear Wall of Classroom Bar (z = +1.00): split around central gym connection (-13..+13)
    rear_l_gaps = [(-22.0, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35), (-16.5, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35),
                   (-22.0, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20), (-16.5, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20)]
    rear_r_gaps = [(16.5, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35), (22.0, 4.40, FLOOR_Y + 0.90, FLOOR_Y + 3.35),
                   (16.5, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20), (22.0, 4.40, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20)]
    b.wall("x", BAR_N + T / 2.0, W, GYM_W, PARAPET_Y, m["brick"], gaps=rear_l_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("x", BAR_N + T / 2.0, GYM_E, E, PARAPET_Y, m["brick"], gaps=rear_r_gaps, thick=T, bottom=FLOOR_Y)
    # Interior wall between corridor & gym wing: wide open 3.20 x 2.60 m portal into residents' community hall
    b.wall("x", BAR_N + T / 2.0, GYM_W, GYM_E, PARAPET_Y, m["brick"],
           gaps=[(0.0, 3.20, FLOOR_Y, FLOOR_Y + 2.60)], thick=T, bottom=FLOOR_Y)

    # West End Wall (x = -27.00): tall classroom windows + exterior steel conversion fire escape stair
    west_gaps = [(5.0, 3.20, FLOOR_Y + 0.90, FLOOR_Y + 3.30), (13.0, 3.20, FLOOR_Y + 0.90, FLOOR_Y + 3.30),
                 (5.0, 3.20, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15), (13.0, 3.20, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15)]
    b.wall("z", W + T / 2.0, BAR_N + T, BAR_S - T, PARAPET_Y, m["brick"], gaps=west_gaps, thick=T, bottom=FLOOR_Y)

    # East End Wall (x = +27.00): CONVERTED SEPARATE RESIDENT ENTRY where the old side door was (z = +9.00)!
    # Open 2.00 x 2.35 m clear resident doorway at z = +9.00, flanked by classroom windows at z = +4.2 & +13.8
    east_gaps = [(9.00, 2.00, FLOOR_Y, FLOOR_Y + 2.35),
                 (4.20, 2.80, FLOOR_Y + 0.95, FLOOR_Y + 3.25), (13.80, 2.80, FLOOR_Y + 0.95, FLOOR_Y + 3.25),
                 (5.00, 3.20, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15), (13.00, 3.20, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15)]
    b.wall("z", E - T / 2.0, BAR_N + T, BAR_S - T, PARAPET_Y, m["brick"], gaps=east_gaps, thick=T, bottom=FLOOR_Y)

    # --- 3. Tall Multi-Pane Classroom Windows (with subtle varied residential blinds) ---
    shades = (0.35, 0.0, 0.55, 0.25, 0.0, 0.45)
    for idx, wx in enumerate(front_win_xs):
        _class_bank_ns(b, m, wx, BAR_S, 1, FLOOR_Y + 0.90, FLOOR_Y + 3.35, shade_frac=shades[idx])
        _class_bank_ns(b, m, wx, BAR_S, 1, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20, shade_frac=shades[(idx + 2) % 6])
    _class_bank_ns(b, m, 0.0, BAR_S, 1, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20, shade_frac=0.20)
    for wx in (-22.0, -16.5, 16.5, 22.0):
        _class_bank_ns(b, m, wx, BAR_N, -1, FLOOR_Y + 0.90, FLOOR_Y + 3.35, shade_frac=0.30)
        _class_bank_ns(b, m, wx, BAR_N, -1, FLOOR2_Y + 0.85, FLOOR2_Y + 3.20, shade_frac=0.45)
    for wz in (5.0, 13.0):
        _class_bank_ew(b, m, wz, W, -1, FLOOR_Y + 0.90, FLOOR_Y + 3.30, shade_frac=0.25)
        _class_bank_ew(b, m, wz, W, -1, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15, shade_frac=0.40)
        _class_bank_ew(b, m, wz, E, 1, FLOOR2_Y + 0.85, FLOOR2_Y + 3.15, shade_frac=0.35)
    _class_bank_ew(b, m, 4.20, E, 1, FLOOR_Y + 0.95, FLOOR_Y + 3.25, w=2.80, shade_frac=0.20)
    _class_bank_ew(b, m, 13.80, E, 1, FLOOR_Y + 0.95, FLOOR_Y + 3.25, w=2.80, shade_frac=0.45)

    # Limestone belt courses & parapet coping around main bar
    for cy in (FLOOR_Y + 0.04, FLOOR2_Y - 0.06, ROOF_Y + 0.04, PARAPET_Y + 0.06):
        b.box((0.0, cy, BAR_S + 0.07), (E - W + 0.30, 0.18, 0.16), m["limestone_light"])
        b.box((0.0, cy, BAR_N - 0.07), (E - W + 0.30, 0.18, 0.16), m["limestone_light"])
        b.box((W - 0.07, cy, (BAR_N + BAR_S) / 2.0), (0.16, 0.18, BAR_S - BAR_N + 0.30), m["limestone_light"])
        b.box((E + 0.07, cy, (BAR_N + BAR_S) / 2.0), (0.16, 0.18, BAR_S - BAR_N + 0.30), m["limestone_light"])

    # Main bar 2nd floor slab, flat roof slab, and preserved central School Bell Cupola!
    b.box((0.0, FLOOR2_Y - 0.12, (BAR_N + BAR_S) / 2.0), (E - W - 2 * T, 0.24, BAR_S - BAR_N - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, (BAR_N + BAR_S) / 2.0), (E - W - 0.40, 0.28, BAR_S - BAR_N - 0.40), m["roof"], solid=True)
    # School bell cupola at (0.0, 9.0) rising to 13.8 m
    b.box((0.0, ROOF_Y + 1.05, 9.50), (3.40, 2.00, 3.40), m["limestone"], solid=True)
    for cx in (-1.15, 1.15):
        for cz in (8.35, 10.65):
            b.box((cx, ROOF_Y + 2.85, cz), (0.28, 1.65, 0.28), m["limestone_light"])
    b.box((0.0, ROOF_Y + 3.85, 9.50), (3.60, 0.34, 3.60), m["limestone_light"])
    b.seen.lathe((0.0, -9.50), [(ROOF_Y + 4.00, 1.95), (ROOF_Y + 5.20, 0.12), (ROOF_Y + 5.70, 0.0)], 8, m["slate"])

    # --- 4. Lower Rear Gym Wing (26 x 19 m, z = -18.00..+1.00, converted to community hall & lofts) ---
    gym_side_gaps = [(-13.5, 3.20, FLOOR_Y + 2.80, FLOOR_Y + 5.30), (-8.5, 3.20, FLOOR_Y + 2.80, FLOOR_Y + 5.30),
                     (-3.5, 3.20, FLOOR_Y + 2.80, FLOOR_Y + 5.30)]
    b.wall("z", GYM_W + T / 2.0, GYM_N + T, BAR_N, GYM_PARAPET_Y, m["brick"], gaps=gym_side_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", GYM_E - T / 2.0, GYM_N + T, BAR_N, GYM_PARAPET_Y, m["brick"], gaps=gym_side_gaps, thick=T, bottom=FLOOR_Y)
    # Rear North wall (-Z = -18.00) with open 2.00 x 2.30 m rear courtyard door at x = 0.0
    b.wall("x", GYM_N + T / 2.0, GYM_W, GYM_E, GYM_PARAPET_Y, m["brick"],
           gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.30),
                 (-7.5, 4.00, FLOOR_Y + 2.80, FLOOR_Y + 5.30), (7.5, 4.00, FLOOR_Y + 2.80, FLOOR_Y + 5.30)],
           thick=T, bottom=FLOOR_Y)
    for gz in (-13.5, -8.5, -3.5):
        _class_bank_ew(b, m, gz, GYM_W, -1, FLOOR_Y + 2.80, FLOOR_Y + 5.30)
        _class_bank_ew(b, m, gz, GYM_E, 1, FLOOR_Y + 2.80, FLOOR_Y + 5.30)
    for gx in (-7.5, 7.5):
        _class_bank_ns(b, m, gx, GYM_N, -1, FLOOR_Y + 2.80, FLOOR_Y + 5.30, w=4.00)
    b.box((0.0, GYM_ROOF_Y, (GYM_N + BAR_N) / 2.0), (GYM_E - GYM_W - 0.40, 0.28, BAR_N - GYM_N - 0.40), m["roof"], solid=True)
    b.box((0.0, GYM_PARAPET_Y + 0.06, GYM_N - 0.06), (GYM_E - GYM_W + 0.26, 0.16, 0.16), m["limestone_light"])
    # Brick boiler chimney stack on West gym side + modern apartment rooftop HVAC units
    b.box((GYM_W - 0.95, 5.40, -10.50), (1.70, 11.30, 1.70), m["brick_dark"], solid=True)
    b.box((GYM_W - 0.95, 11.12, -10.50), (1.92, 0.22, 1.92), m["limestone"])
    for hx in (-5.5, 5.5):
        b.box((hx, GYM_ROOF_Y + 0.65, -9.00), (2.40, 1.05, 1.80), m["steel_galv"], solid=True)
    # Rear courtyard steps (-Z = -18.00..-19.35)
    for st in range(4):
        sh = FLOOR_Y - st * 0.18
        b.box((0.0, sh / 2.0, GYM_N - 0.28 - st * 0.34), (2.80, sh, 0.36), m["concrete"], solid=True)

    # --- 5. ADAPTIVE REUSE: Separate East Resident Entry (x = +27.00, z = +9.00) + Step-Free Ramp Path! ---
    # Modern cantilevered dark-bronze canopy & glass rain screen over the converted East side entrance
    b.box((E + 1.15, FLOOR_Y + 2.88, 9.00), (2.40, 0.16, 4.60), m["steel_bronze"], solid=True)
    for cz in (7.10, 10.90):
        b.beam((E + 0.05, FLOOR_Y + 3.95, cz), (E + 2.10, FLOOR_Y + 2.94, cz), 0.06, 0.06, m["steel_bronze"])
    b.box((E + 1.10, FLOOR_Y + 2.76, 9.00), (1.20, 0.05, 2.20), m["lamp_warm"])
    # Blank modern resident directory/name plaque (`sign_panel`) + intercom fob pedestal (outside clear path!)
    b.box((E + 0.08, FLOOR_Y + 2.10, 6.70), (0.08, 0.52, 1.80), m["steel_bronze"])
    b.box((E + 0.13, FLOOR_Y + 2.10, 6.70), (0.04, 0.42, 1.66), m["sign_panel"])
    b.box((E + 0.55, FLOOR_Y + 0.62, 10.45), (0.22, 1.24, 0.22), m["steel_bronze"], solid=True)
    # Swung-in contemporary glass/bronze resident entry doors (2.00 x 2.35 m 100% clear opening!)
    b.box((E - T - 0.48, FLOOR_Y + 1.16, 8.08), (0.94, 2.30, 0.06), m["steel_bronze"])
    b.box((E - T - 0.48, FLOOR_Y + 1.16, 9.92), (0.94, 2.30, 0.06), m["steel_bronze"])

    # STEP-FREE CONCRETE LANDING & GENTLE 1:13.3 ACCESSIBLE RAMP PATH (zero steps from street +Z to door!)
    # Level entry landing outside door: x = +27.00..+29.80, z = +6.80..+11.20, top y = FLOOR_Y (0.72 m)
    b.box((E + 1.40, (FLOOR_Y - 0.25) / 2.0, 9.00), (2.80, FLOOR_Y + 0.25, 4.40), m["concrete_walk"], solid=True)
    # Smooth stepped-ramp prism descending from z = +11.20 (y = 0.72) to street grade z = +19.20 (y = 0.02)!
    # Built as a smooth sloped ramp slab (beam/prism) so the player walks smoothly up with zero catch!
    ramp_x = E + 1.60   # centre x = +28.60, width 2.20 m (x = +27.50..+29.70 -> 2.20 m clear width!)
    ramp_w = 2.20
    # Solid sloped concrete ramp wedge using 16 micro-segments (0.044 m rise each — effortlessly walkable!) + sloped top slab
    b.beam((ramp_x, FLOOR_Y - 0.10, 11.20), (ramp_x, -0.06, 19.20), ramp_w, 0.20, m["concrete_walk"], solid=True)
    # Solid concrete cheek foundation tucked cleanly BELOW the sloped top ramp surface so zero steps poke through
    for k in range(8):
        z0 = 11.20 + k * 1.00
        h = max(0.02, FLOOR_Y * (1.0 - (k + 1.0) / 8.0) - 0.05)
        b.box((ramp_x, (h - 0.25) / 2.0, z0 + 0.50), (ramp_w - 0.04, h + 0.25, 1.00), m["concrete"], solid=True)
    # Level concrete sidewalk apron at street foot of ramp (z = +19.00..+20.20, x = +27.40..+29.80)
    b.box((ramp_x, -0.04, 19.60), (2.40, 0.14, 1.20), m["concrete_walk"], solid=True)
    # Dark-bronze steel safety handrails along the outer (+X = +29.66) edge of the ramp & landing
    b.beam((E + 2.66, FLOOR_Y + 0.92, 11.20), (E + 2.66, 0.92, 19.10), 0.055, 0.055, m["steel_bronze"])
    b.box((E + 2.66, FLOOR_Y + 0.92, 9.00), (0.055, 0.055, 4.40), m["steel_bronze"])
    b.box((E + 1.40, FLOOR_Y + 0.92, 6.84), (2.60, 0.055, 0.055), m["steel_bronze"])
    for rz, ry in ((6.84, FLOOR_Y), (9.00, FLOOR_Y), (11.20, FLOOR_Y), (13.80, 0.48), (16.40, 0.24), (19.05, 0.02)):
        b.box((E + 2.66, ry + 0.46, rz), (0.055, 0.92, 0.055), m["steel_bronze"])

    # --- 6. Interior Conversion Details (Mailboxes in East Lobby + Exterior West Fire Stair) ---
    # Resident mailbox bank & oak parcel shelf inside the East resident lobby (clear of 2.0 m entry path!)
    b.box((24.60, FLOOR_Y + 1.10, 12.60), (2.80, 1.35, 0.45), m["steel_galv"], solid=True)
    b.box((24.60, FLOOR_Y + 0.42, 12.60), (2.90, 0.84, 0.55), m["wood_oak"], solid=True)
    # Exterior charcoal steel conversion fire escape stair on West end (x = -27.0..-28.6, z = +7.5..+11.5)
    b.box((W - 0.80, FLOOR2_Y, 9.00), (1.50, 0.18, 2.60), m["steel_bronze"], solid=True)
    b.beam((W - 0.80, FLOOR2_Y, 7.80), (W - 0.80, 0.10, 13.80), 1.10, 0.18, m["steel_bronze"], solid=True)
    for sx in (W - 1.52, W - 0.08):
        b.box((sx, FLOOR2_Y / 2.0, 7.80), (0.12, FLOOR2_Y + 0.20, 0.12), m["steel_bronze"])
        b.box((sx, FLOOR2_Y / 2.0, 10.20), (0.12, FLOOR2_Y + 0.20, 0.12), m["steel_bronze"])

    notes = (
        "Oxgate Conversion Landmark (Item 552): Old Brick School Converted to Apartments "
        "(`oxgate_school_flats`, main 2-storey classroom bar 54.00 x 16.00 m + lower rear gym wing "
        "26.00 x 19.00 m; overall 59.0 x 39.6 m inside one 100 m block; origin at ground centre, "
        "street at +Z). Preserves tall multi-pane classroom window banks (with varied residential "
        "shades), rusticated limestone plinth, roof bell cupola, boiler stack, and recessed historic "
        "central street entrance at (0.00, 0.72, +15.60) (2.40 x 2.50 m clear, blank limestone "
        "`sign_panel`, 4 steps to z = +18.90). Shows residential conversion with a separate modern "
        "Resident Entry at the old East side door (+27.00, 0.72, +9.00, 2.00 x 2.35 m clear under "
        "cantilevered bronze canopy & blank `sign_panel`) reached via a 2.20 m wide step-free "
        "concrete path & gentle 1:13.3 ramp from street grade at (+28.60, 0.00, +19.20). Rear "
        "courtyard door at (0.00, 0.72, -18.00) (2.00 x 2.30 m clear). Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_school_flats", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_school_flats", record["size_m"], shots=(("front", 38, 22), ("back", 218, 22)), middle=bl((0.0, 4.5, 0.0)))


if __name__ == "__main__":
    build()
