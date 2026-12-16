"""Oxgate Conversion Landmark (Item 552): Former Textile Mill Converted to Lofts
(`oxgate_mill_flats`, 68.0 x 18.0 m 4-storey brick mill with continuous clerestory roof monitor,
22.4 m projecting East-front brick stair tower, 25.0 m NW brick smokestack, preserved West-front
1.20 m raised loading platform, and grade-level resident main entrance at the stair tower base).

Run with:  python3 art/build.py oxgate_mill_flats
Writes mods/base/models/oxgate_mill_flats.glb and art/data/oxgate_mill_flats.json.

Origin at ground centre, street front at +Z. Fits cleanly inside one 100 m block (overall
72.2 x 29.2 m). Distinct industrial silhouette from `oxgate_school_flats` and
`oxgate_county_home_flats`:
  * Long repeated 14-bay x 4-storey industrial factory window grid framed by rhythmic brick
    pilasters, stone sills, dark steel mullions, and a full-length glazed clerestory roof monitor.
  * Higher Brick Stair Tower projecting on the East half of the +Z front (x = +19.5..+26.5,
    z = +10.0..+15.0, rising to 22.4 m with slate pyramidal roof), housing the GRADE-LEVEL
    resident main entrance at (+23.00, 0.04, +15.00) (2.40 x 2.60 m clear opening under a steel
    canopy & blank `sign_panel`, reached directly from the street via a 6.0 m wide level sidewalk
    plaza from z = +21.00 — completely clear of the loading platform!).
  * Old raised 1.20 m concrete & timber Loading Platform preserved along the West half of the +Z
    front (x = -34.0..-6.0, z = +10.0..+13.4) with rubber dock bumpers, cantilevered iron rain
    canopy, former freight bays, and black steel conversion safety railings (ends 26 m west of the
    grade-level resident entrance path).
  * Walkable grade-level tower lobby & exposed-timber ground-floor loft hall leading through to a
    grade-level rear courtyard door at (+23.00, 0.04, -8.00) (2.00 x 2.40 m clear).
  * Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#7e3f31",
    "brick_dark": "#5e2d22",
    "brick_pier": "#6e3528",
    "limestone": "#cfc8b8",
    "concrete": "#929088",
    "concrete_walk": "#b5b0a5",
    "steel_black": "#2b3035",
    "steel_iron": "#43494f",
    "glass": "#243540",
    "shade_warm": "#d7cdb6",
    "sign_panel": "#ece6d8",
    "roof": "#393d42",
    "slate": "#363e47",
    "timber": "#6c4c32",
    "floor_wood": "#866240",
    "plaster": "#e8e3d8",
    "rubber": "#1f2124",
    "lamp_warm": "#f5e3ba",
    "steel_galv": "#969ea6",
}

W, E = -34.00, 34.00           # 68.00 m long mill block
N, S = -8.00, 10.00            # 18.00 m deep mill block
T = 0.50

FLOOR_Y = 0.04                 # Grade-level ground floor at stair tower & East loft lobby!
F2_Y, F3_Y, F4_Y = 4.00, 7.60, 11.20
ROOF_Y = 14.80
CORNICE_Y = 15.45

# Projecting Brick Stair Tower on East half of +Z street face (x = +19.50..+26.50, z = +10.00..+15.00)
TW_W, TW_E = 19.50, 26.50
TW_S = 15.00
TW_TOP = 20.20

# Preserved Old Raised Loading Platform on West half of +Z face (x = -34.00..-6.00, z = +10.00..+13.40)
DOCK_W, DOCK_E = -34.00, -6.00
DOCK_S = 13.40
DOCK_Y = 1.20


def _mill_window_ns(b, m, x, z_face, sgn, y0, y1, w=2.55, shade=0.0):
    """Tall industrial multi-pane factory loft window with limestone sill, brick arch lintel & steel grid."""
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2.0)), (w, h, 0.16))
    if shade > 0.05:
        sh = h * shade
        b.box((x, y1 - sh / 2.0 - 0.04, z_face - sgn * (T / 2.0 + 0.06)), (w - 0.10, sh, 0.04), m["shade_warm"])
    # Stone sill & projecting dark-brick segmental header band
    b.box((x, y0 - 0.07, z_face + sgn * 0.08), (w + 0.22, 0.14, 0.20), m["limestone"])
    b.box((x, y1 + 0.10, z_face + sgn * 0.05), (w + 0.18, 0.20, 0.14), m["brick_dark"])
    # Dark steel industrial factory sash muntins (3x3 industrial grid)
    for mx in (-w / 3.0, w / 3.0):
        b.box((x + mx, yc, z_face - sgn * 0.08), (0.06, h, 0.07), m["steel_black"])
    for my in (y0 + h * 0.33, y0 + h * 0.67):
        b.box((x, my, z_face - sgn * 0.08), (w, 0.06, 0.07), m["steel_black"])


def _mill_window_ew(b, m, z, x_face, sgn, y0, y1, w=2.40, shade=0.0):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x_face - sgn * (T / 2.0), yc, z), (0.06, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2.0), yc, z), (0.16, h, w))
    if shade > 0.05:
        sh = h * shade
        b.box((x_face - sgn * (T / 2.0 + 0.06), y1 - sh / 2.0 - 0.04, z), (0.04, sh, w - 0.10), m["shade_warm"])
    b.box((x_face + sgn * 0.08, y0 - 0.07, z), (0.20, 0.14, w + 0.22), m["limestone"])
    b.box((x_face + sgn * 0.05, y1 + 0.10, z), (0.14, 0.20, w + 0.18), m["brick_dark"])
    for mz in (-w / 3.0, w / 3.0):
        b.box((x_face - sgn * 0.08, yc, z + mz), (0.07, h, 0.06), m["steel_black"])
    b.box((x_face - sgn * 0.08, yc, z), (0.07, 0.06, w), m["steel_black"])


def build():
    oc.reset()
    shiny = ("glass", "steel_black", "steel_iron", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("oxgate_mill_flats")
    b.first = m["brick"]

    # --- 1. Grade-Level Mill Foundation Slab (-0.25..+0.04 m) & Interior Exposed-Timber Loft Hall ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (N + S) / 2.0), (E - W + 0.20, FLOOR_Y + 0.25, S - N + 0.20), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, (N + S) / 2.0), (E - W - 2 * T, 0.03, S - N - 2 * T), m["floor_wood"])

    # --- 2. Long 4-Storey Brick Mill Shell (68.0 x 18.0 m, 14 repeated structural window bays!) ---
    bay_xs = [-30.0 + i * 4.60 for i in range(14)]  # -30.0 .. +29.8 m (14 rhythmic factory bays!)
    floor_win_bands = (
        (FLOOR_Y + 1.25, FLOOR_Y + 3.45),
        (F2_Y + 0.85, F2_Y + 3.05),
        (F3_Y + 0.85, F3_Y + 3.05),
        (F4_Y + 0.85, F4_Y + 3.05),
    )

    # South Street Facade (+Z = +10.00): split cleanly around the projecting Stair Tower (+19.50..+26.50)!
    # Ground floor on West loading dock has former freight bay openings (glazed/fixed) and East has loft windows
    south_l_gaps = []
    south_r_gaps = []
    for idx, bx in enumerate(bay_xs):
        if TW_W - 1.2 <= bx <= TW_E + 1.2:
            continue  # covered by projecting Brick Stair Tower!
        target = south_l_gaps if bx < TW_W else south_r_gaps
        for f_i, (y0, y1) in enumerate(floor_win_bands):
            if f_i == 0 and bx < DOCK_E - 1.0 and idx in (1, 3, 5):
                # Former freight loading doors along raised dock (wide bricked/glazed loft doors at dock level 1.20 m)
                target.append((bx, 2.80, DOCK_Y, DOCK_Y + 2.50))
            else:
                target.append((bx, 2.55, y0, y1))

    b.wall("x", S - T / 2.0, W, TW_W, CORNICE_Y, m["brick"], gaps=south_l_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, TW_E, E, CORNICE_Y, m["brick"], gaps=south_r_gaps, thick=T, bottom=FLOOR_Y)
    # Interior wall between Stair Tower & main mill hall: wide 3.00 x 2.80 m open brick lobby arch at x = +23.00!
    b.wall("x", S - T / 2.0, TW_W, TW_E, CORNICE_Y, m["brick"],
           gaps=[(23.00, 3.00, FLOOR_Y, FLOOR_Y + 2.80)], thick=T, bottom=FLOOR_Y)

    # North Rear Wall (-Z = -8.00): full 14-bay industrial window grid + grade-level rear courtyard door in bay #12 (x = +25.20)
    north_gaps = []
    for bx in bay_xs:
        for f_i, (y0, y1) in enumerate(floor_win_bands):
            if f_i == 0 and abs(bx - 25.20) < 0.5:
                continue
            north_gaps.append((bx, 2.55, y0, y1))
    north_gaps.append((25.20, 2.00, FLOOR_Y, FLOOR_Y + 2.40))  # Open rear courtyard door cleanly inside bay #12!
    b.wall("x", N + T / 2.0, W, E, CORNICE_Y, m["brick"], gaps=north_gaps, thick=T, bottom=FLOOR_Y)

    # West (-X = -34.00) & East (+X = +34.00) End Walls (3 regular bays across 18.0 m depth)
    end_zs = (-4.20, 1.00, 6.20)
    end_gaps = [(ez, 2.40, y0, y1) for ez in end_zs for (y0, y1) in floor_win_bands]
    b.wall("z", W + T / 2.0, N + T, S - T, CORNICE_Y, m["brick"], gaps=end_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, CORNICE_Y, m["brick"], gaps=end_gaps, thick=T, bottom=FLOOR_Y)

    # Populate all repeated factory loft windows & rhythmic exterior brick pilasters!
    for idx, bx in enumerate(bay_xs):
        for f_i, (y0, y1) in enumerate(floor_win_bands):
            sh = (0.0, 0.30, 0.50, 0.20)[(idx + f_i) % 4]
            if not (TW_W - 1.2 <= bx <= TW_E + 1.2):
                if f_i == 0 and bx < DOCK_E - 1.0 and idx in (1, 3, 5):
                    # Converted industrial freight-door glazing on the raised loading platform
                    _mill_window_ns(b, m, bx, S, 1, DOCK_Y, DOCK_Y + 2.50, w=2.80, shade=0.25)
                else:
                    _mill_window_ns(b, m, bx, S, 1, y0, y1, shade=sh)
            if not (f_i == 0 and abs(bx - 25.20) < 0.5):
                _mill_window_ns(b, m, bx, N, -1, y0, y1, shade=sh)
    for ez in end_zs:
        for f_i, (y0, y1) in enumerate(floor_win_bands):
            _mill_window_ew(b, m, ez, W, -1, y0, y1, shade=0.25 if f_i % 2 else 0.0)
            _mill_window_ew(b, m, ez, E, 1, y0, y1, shade=0.35 if f_i % 2 else 0.15)

    # Rhythmic projecting brick structural pilasters between every window bay (hallmark of textile mills!)
    for i in range(15):
        px = -32.30 + i * 4.60
        if not (TW_W - 0.4 <= px <= TW_E + 0.4):
            b.box((px, CORNICE_Y / 2.0, S + 0.10), (0.58, CORNICE_Y, 0.22), m["brick_pier"])
        b.box((px, CORNICE_Y / 2.0, N - 0.10), (0.58, CORNICE_Y, 0.22), m["brick_pier"])

    # Corbelled brick cornice bands & limestone coping around the 4-storey mill block
    for cy, ext in ((CORNICE_Y - 0.42, 0.18), (CORNICE_Y - 0.18, 0.30), (CORNICE_Y + 0.06, 0.34)):
        mat_c = m["limestone"] if cy > CORNICE_Y else m["brick_dark"]
        b.box((0.0, cy, S + ext / 2.0), (E - W + ext * 2, 0.18, ext), mat_c)
        b.box((0.0, cy, N - ext / 2.0), (E - W + ext * 2, 0.18, ext), mat_c)
        b.box((W - ext / 2.0, cy, (N + S) / 2.0), (ext, 0.18, S - N + ext * 2), mat_c)
        b.box((E + ext / 2.0, cy, (N + S) / 2.0), (ext, 0.18, S - N + ext * 2), mat_c)

    # Interior floor slabs & heavy exposed timber loft columns along ground-floor lobby corridor
    b.box((0.0, F2_Y - 0.12, (N + S) / 2.0), (E - W - 2 * T, 0.24, S - N - 2 * T), m["timber"], solid=True)
    b.box((0.0, ROOF_Y, (N + S) / 2.0), (E - W - 0.40, 0.28, S - N - 0.40), m["roof"], solid=True)
    for cx in (-24.0, -12.0, 0.0, 12.0, 18.0, 28.0):
        b.box((cx, F2_Y / 2.0, 1.00), (0.36, F2_Y, 0.36), m["timber"], solid=True)
    # Resident mailbox bank & loft bench inside the East ground-floor lobby (clear of straight hall path!)
    b.box((16.50, 1.05, 8.60), (3.20, 1.45, 0.48), m["steel_galv"], solid=True)
    b.box((16.50, 0.35, 8.60), (3.30, 0.70, 0.56), m["timber"], solid=True)

    # --- 3. Continuous Glazed Clerestory Roof Monitor (56 x 6.4 m, y = 14.80..17.65 m — unique mill silhouette!) ---
    mon_w, mon_d = 56.00, 6.40
    mon_cz = 1.00
    b.box((0.0, ROOF_Y + 1.35, mon_cz), (mon_w, 2.50, mon_d), m["brick_dark"], solid=True)
    # Continuous ribbon of factory clerestory glazing along both long sides of the roof monitor
    for sz in (-1, 1):
        b.box((0.0, ROOF_Y + 1.45, mon_cz + sz * (mon_d / 2.0 + 0.02)), (mon_w - 1.20, 1.45, 0.06), m["glass"])
        for mx in range(-26, 27, 4):
            b.box((float(mx), ROOF_Y + 1.45, mon_cz + sz * (mon_d / 2.0 + 0.04)), (0.12, 1.50, 0.08), m["steel_black"])
    # Low-pitched monitor roof cap
    b.box((0.0, ROOF_Y + 2.72, mon_cz), (mon_w + 0.70, 0.26, mon_d + 0.90), m["slate"], solid=True)
    b.box((0.0, ROOF_Y + 2.95, mon_cz), (mon_w + 0.40, 0.24, mon_d * 0.52), m["slate"])

    # --- 4. HIGHER BRICK STAIR TOWER (+19.5..+26.5, +10.0..+15.0, height 22.4 m) & GRADE-LEVEL RESIDENT ENTRY! ---
    tw_cx = (TW_W + TW_E) / 2.0  # +23.00 m
    tw_cz = (S + TW_S) / 2.0     # +12.50 m
    tw_w = TW_E - TW_W           # 7.00 m
    tw_d = TW_S - S              # 5.00 m
    b.box((tw_cx, (FLOOR_Y - 0.25) / 2.0, tw_cz), (tw_w + 0.20, FLOOR_Y + 0.25, tw_d + 0.20), m["concrete"], solid=True)
    b.box((tw_cx, FLOOR_Y + 0.015, tw_cz), (tw_w - 2 * T, 0.03, tw_d - 2 * T), m["concrete_walk"])

    # South front tower wall (+Z = +15.00): OPEN 2.40 x 2.60 m GRADE-LEVEL RESIDENT MAIN ENTRANCE!
    tw_s_gaps = [
        (tw_cx, 2.40, FLOOR_Y, FLOOR_Y + 2.60),       # Grade-level clear main loft entrance!
        (tw_cx, 2.60, 5.20, 7.30),
        (tw_cx, 2.60, 8.90, 11.00),
        (tw_cx, 2.60, 12.60, 14.70),
        (tw_cx, 3.40, 16.40, 18.80),                   # Tall upper tower belfry/loft-stair lantern window!
    ]
    b.wall("x", TW_S - T / 2.0, TW_W, TW_E, TW_TOP, m["brick"], gaps=tw_s_gaps, thick=T, bottom=FLOOR_Y)
    # West & East stair tower walls (z = +10.0..+15.0)
    tw_side_gaps = [(tw_cz, 1.80, 5.20, 7.30), (tw_cz, 1.80, 8.90, 11.00),
                    (tw_cz, 1.80, 12.60, 14.70), (tw_cz, 2.20, 16.40, 18.80)]
    b.wall("z", TW_W + T / 2.0, S, TW_S - T, TW_TOP, m["brick"], gaps=tw_side_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", TW_E - T / 2.0, S, TW_S - T, TW_TOP, m["brick"], gaps=tw_side_gaps, thick=T, bottom=FLOOR_Y)
    # Tower upper North wall rising cleanly above the mill roof (y = ROOF_Y..TW_TOP)
    b.wall("x", S + T / 2.0, TW_W, TW_E, TW_TOP, m["brick"],
           gaps=[(tw_cx, 3.40, 16.40, 18.80)], thick=T, bottom=ROOF_Y)

    # Populate stair tower upper windows & tall cornice + pyramidal slate tower roof (20.20..22.55 m)
    for y0, y1, ww in ((5.20, 7.30, 2.60), (8.90, 11.00, 2.60), (12.60, 14.70, 2.60), (16.40, 18.80, 3.40)):
        _mill_window_ns(b, m, tw_cx, TW_S, 1, y0, y1, w=ww)
    _mill_window_ns(b, m, tw_cx, S, -1, 16.40, 18.80, w=3.40)
    for y0, y1, ww in ((5.20, 7.30, 1.80), (8.90, 11.00, 1.80), (12.60, 14.70, 1.80), (16.40, 18.80, 2.20)):
        _mill_window_ew(b, m, tw_cz, TW_W, -1, y0, y1, w=ww)
        _mill_window_ew(b, m, tw_cz, TW_E, 1, y0, y1, w=ww)
    b.box((tw_cx, TW_TOP, tw_cz), (tw_w + 0.65, 0.36, tw_d + 0.65), m["limestone"], solid=True)
    # Steep pyramidal industrial slate cap on the stair tower (rises cleanly to 22.55 m!)
    for k in range(6):
        f = k / 6.0
        b.box((tw_cx, TW_TOP + 0.35 + k * 0.36, tw_cz),
              (max(0.50, (tw_w + 0.50) * (1.0 - f * 0.88)), 0.38, max(0.40, (tw_d + 0.50) * (1.0 - f * 0.88))),
              m["slate"], solid=True)
    b.box((tw_cx, TW_TOP + 2.55, tw_cz), (0.36, 0.65, 0.36), m["steel_black"])  # finial lightning rod base

    # GRADE-LEVEL RESIDENT ENTRY CANOPY, BLANK `sign_panel`, AND STRAIGHT LEVEL SIDEWALK PLAZA (+Z = +15..+21 m)!
    # Steel & glass entry canopy overhanging the grade-level doorway (clear height 3.05 m)
    b.box((tw_cx, 3.16, TW_S + 1.25), (4.80, 0.16, 2.50), m["steel_black"], solid=True)
    for sx in (tw_cx - 2.00, tw_cx + 2.00):
        b.beam((sx, 4.30, TW_S + 0.04), (sx, 3.22, TW_S + 2.20), 0.07, 0.07, m["steel_black"])
    b.box((tw_cx, 3.04, TW_S + 1.20), (2.40, 0.05, 1.20), m["lamp_warm"])
    # Blank loft building sign board (`sign_panel`, 4.20 x 0.65 m) on canopy front fascia
    b.box((tw_cx, 3.60, TW_S + 2.48), (4.20, 0.65, 0.09), m["sign_panel"])
    # Swung-in double loft entry doors inside the 2.40 x 2.60 m clear opening
    for sx in (-1, 1):
        b.box((tw_cx + sx * 1.15, FLOOR_Y + 1.28, TW_S - T - 0.50), (0.07, 2.52, 0.96), m["steel_black"])
    # Wide 6.00 m level grade-level concrete entry plaza running straight from street kerb (z = +21.00) to door!
    b.box((tw_cx, -0.04, 18.00), (6.00, 0.14, 6.00), m["concrete_walk"], solid=True)
    # Low stone/brick planter walls flanking the level entry path (leaving full 4.60 m clear walkway!)
    for sx in (tw_cx - 2.75, tw_cx + 2.75):
        b.box((sx, 0.28, 18.50), (0.55, 0.64, 4.60), m["brick_dark"], solid=True)
        b.box((sx, 0.62, 18.50), (0.62, 0.08, 4.68), m["limestone"])
    # Rear grade-level courtyard door swung-in leaf (+25.20, -8.00, cleanly between pilasters +22.9 & +27.5)
    b.box((24.26, FLOOR_Y + 1.18, N + T + 0.48), (0.07, 2.36, 0.92), m["steel_black"])
    b.box((25.20, -0.04, N - 1.20), (3.40, 0.14, 2.40), m["concrete_walk"], solid=True)

    # --- 5. OLD RAISED LOADING PLATFORM (West Half of +Z Face: x = -34.0..-6.0, z = +10.0..+13.4, y = 1.20 m) ---
    dock_cx = (DOCK_W + DOCK_E) / 2.0  # -20.00 m
    dock_w = DOCK_E - DOCK_W           # 28.00 m
    dock_cz = (S + DOCK_S) / 2.0       # +11.70 m
    dock_d = DOCK_S - S                # 3.40 m
    b.box((dock_cx, (DOCK_Y - 0.25) / 2.0, dock_cz), (dock_w, DOCK_Y + 0.25, dock_d), m["concrete"], solid=True)
    # Heavy timber & steel dock edge nosing + black rubber truck bumpers along the +Z loading edge
    b.box((dock_cx, DOCK_Y - 0.08, DOCK_S + 0.05), (dock_w + 0.06, 0.22, 0.12), m["timber"])
    for bx in (-31.0, -25.4, -19.8, -14.2, -8.6):
        b.box((bx, DOCK_Y - 0.14, DOCK_S + 0.14), (0.55, 0.42, 0.16), m["rubber"])
    # Cantilevered historic steel-framed corrugated loading dock canopy (y = 4.65 m)
    b.beam((dock_cx, 4.88, S + 0.10), (dock_cx, 4.48, DOCK_S + 0.45), dock_w + 0.40, 0.16, m["steel_iron"], solid=True)
    for cx in (-32.0, -25.5, -19.0, -12.5, -6.5):
        b.beam((cx, 6.20, S + 0.06), (cx, 4.55, DOCK_S + 0.20), 0.08, 0.08, m["steel_black"])
    # Modern black-steel safety guard railing along the preserved loading edge (clearly separating dock edge from yard)
    b.box((dock_cx, DOCK_Y + 1.04, DOCK_S - 0.10), (dock_w - 0.16, 0.06, 0.06), m["steel_black"], solid=True)
    b.box((dock_cx, DOCK_Y + 0.55, DOCK_S - 0.10), (dock_w - 0.16, 0.04, 0.04), m["steel_black"])
    for rx in range(-33, -5, 3):
        b.box((float(rx), DOCK_Y + 0.52, DOCK_S - 0.10), (0.06, 1.04, 0.06), m["steel_black"])
    # End dock safety rail at East dock end (x = -6.00) & small iron service stair at far West end (x = -34.0)
    b.box((DOCK_E - 0.10, DOCK_Y + 1.04, dock_cz), (0.06, 0.06, dock_d - 0.16), m["steel_black"], solid=True)
    b.box((DOCK_W + 0.10, DOCK_Y + 1.04, dock_cz), (0.06, 0.06, dock_d - 0.16), m["steel_black"], solid=True)

    # --- 6. Preserved NW Octagonal Brick Mill Smokestack (x = -36.2, z = -4.2, height 25.0 m) & Loft Balconies ---
    # Tapered 8-sided brick smokestack on square stone plinth (gives unmistakable industrial mill skyline!)
    b.box((-36.20, 2.20, -4.20), (3.00, 4.90, 3.00), m["brick_dark"], solid=True)
    b.seen.lathe((-36.20, 4.20), [
        (4.40, 1.48), (12.00, 1.24), (20.00, 1.00), (24.00, 0.90),
        (24.30, 1.12), (24.95, 1.12), (25.00, 0.78),
    ], 8, [m["brick"], m["brick"], m["brick"], m["brick_dark"], m["limestone"], m["steel_black"]])
    b.solid.lathe((-36.20, 4.20), [(4.40, 1.50), (25.00, 1.12)], 8, m["brick"])

    # Sleek modern black-steel Juliette / loft balconies on East-of-dock residential bays (x = +2.2, +11.4, +29.8)
    for bx in (2.20, 11.40, 29.80):
        for by in (F2_Y, F3_Y, F4_Y):
            b.box((bx, by + 0.06, S + 0.65), (3.10, 0.14, 1.30), m["steel_black"], solid=True)
            b.box((bx, by + 1.04, S + 1.26), (3.10, 0.06, 0.06), m["steel_black"])
            for sx in (-1.50, 0.0, 1.50):
                b.box((bx + sx, by + 0.55, S + 1.26), (0.05, 1.00, 0.05), m["steel_black"])

    notes = (
        "Oxgate Conversion Landmark (Item 552): Former Textile Mill Converted to Lofts "
        "(`oxgate_mill_flats`, 68.00 x 18.00 m 4-storey brick mill + continuous clerestory roof "
        "monitor to 17.75 m + 22.8 m East-front brick stair tower + 25.0 m NW brick smokestack; "
        "overall 72.1 x 29.2 m inside one 100 m block; origin at ground centre, street at +Z). "
        "Long 14-bay x 4-storey repeated factory window grid with brick pilasters and steel mullions, "
        "preserved 1.20 m raised concrete/timber loading platform along the West front (-34.0..-6.0, "
        "z = +10.0..+13.4) with rubber bumpers, iron canopy & safety railing, and modern loft balconies. "
        "Residents reach the GRADE-LEVEL main entrance at the Stair Tower base (+23.00, 0.04, +15.00, "
        "2.40 x 2.60 m clear opening under steel canopy & blank `sign_panel`) straight from the street "
        "along a 6.0 m wide level sidewalk plaza (z = +21.00..+15.00, 26 m east of the loading edge, "
        "never crossing the dock). Grade-level rear courtyard door at (+25.20, 0.04, -8.00) "
        "(2.00 x 2.40 m clear). Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_mill_flats", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_mill_flats", record["size_m"], shots=(("front", 36, 22), ("back", 216, 22)), middle=bl((0.0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
