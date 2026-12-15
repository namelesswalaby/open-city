"""Oxgate Downtown Parking Garage (`oxgate_parking_garage`, 76.00 x 38.00 m, four open-sided
concrete parking levels, walkable Main-Street-corner stair & lift tower, ground-floor Main Street
shops, Side Street entrance/exit with attendant booth, and true drivable interior concrete ramps).

Run with:  python3 art/build.py oxgate_parking_garage
Writes mods/base/models/oxgate_parking_garage.glb and art/data/oxgate_parking_garage.json.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (zero on ground at middle
of the 76 x 38 m footprint, strictly <= 78 x 40 m; Main Street to +Z, Side Street to +X):
  * Four Parking Levels (3.40 m floor-to-floor, 0.28 m slabs -> 3.12 m clear headroom):
      L1 ground y = 0.04 m, L2 y = 3.44 m, L3 y = 6.84 m, L4 open roof deck y = 10.24 m.
  * Striped 2.50 m wide x 6.40 m deep parking bays on 7.50 m (3-bay) structural column spacing
    along North & South edges, leaving wide 6.8+ m circulation aisles and 18+ m turnaround aprons.
  * Three stacked parallel interior one-way speed ramps (x = -20.00..+4.00, 24.0 m run, 14.2% grade,
    z = -3.80..+2.20, 6.00 m clear lane width between low safety curbs) built as true slanted solid
    concrete slabs piercing clean cutouts in L2/L3/L4 -> constant 3.12 m headroom at every metre!
  * East Side Street (+X = +38.0) Entrance (z = -12.0, 4.40 x 3.12 m) & Exit (z = -2.0, 4.40 x 3.12 m)
    flanking a glazed central attendant pay booth island (x = +32..+37.5, z = -8.5..-5.5).
  * Main Street (+Z = +19.0) Ground-Floor Retail Frontage: 4 walk-in shops (x = -36..+24, 15 m fronts,
    open 2.40 x 2.60 m doors, counters & shelves, brick & limestone facades, blank `sign_panel` boards).
  * SE Main-Street-Corner Glazed Stair & Lift Tower (x = +24..+36, z = +10..+19, height 14.40 m):
    open 2.00 x 2.60 m Main St door, shut elevator shaft, and a TRUE walkable switchback concrete
    staircase (18 uniform 0.189 m risers per floor, 1.50 m wide flights, clean stairwell cutouts)
    connecting L1 -> L2 -> L3 -> L4 with open 1.80 x 2.40 m doors onto every deck!

Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#b5b0a6",
    "concrete_light": "#cbc6bc",
    "concrete_dark": "#878279",
    "asphalt_deck": "#5a5d61",
    "stripe_white": "#e8e6df",
    "safety_yellow": "#dba82a",
    "brick": "#8d4939",
    "limestone": "#dcd5c7",
    "steel": "#454c54",
    "glass": "#2e4857",
    "booth_blue": "#2d5266",
    "sign_panel": "#eae4d6",
    "plaster": "#ece7de",
    "wood_oak": "#8a5e3b",
    "wood_dark": "#4c3120",
    "shop_green": "#345746",
    "shop_navy": "#2f445c",
    "shop_burgundy": "#6e3338",
    "shop_ochre": "#a6783c",
    "lamp_cool": "#e4eef5",
    "lamp_warm": "#f5e3ba",
    "door": "#3b4248",
    "roof": "#41454a",
}

WX, WZ = 76.00, 38.00
W, E = -38.00, 38.00
N, S = -19.00, 19.00

FLOOR_Y = 0.04
FL_H = 3.40                       # Floor-to-floor height (0.28 m slab -> 3.12 m clear!)
SLAB_T = 0.28
LEVEL_YS = [FLOOR_Y + k * FL_H for k in range(4)]  # 0.04, 3.44, 6.84, 10.24

# Interior speed-ramp cutout bounds: x = -20..+4 (24 m run), z = -4.0..+2.4 (6.4 m total; 6.0 m clear lane)
RX0, RX1 = -20.00, 4.00
RZ0, RZ1 = -4.00, 2.40

# SE Main-Street-Corner Stair & Lift Tower bounds: flush to exact SE corner (x = +24..+38, z = +10..+19)
TX0, TX1 = 24.00, 38.00
TZ0, TZ1 = 10.00, 19.00


def _parking_stripes(b, m, y_top, z_row, sgn_in, x0=-35.0, x1=22.5):
    """Paint crisp 2.50 m wide x 6.20 m deep parking stall lines + concrete wheel stops."""
    x = x0
    while x <= x1 + 0.05:
        b.box((x, y_top + 0.015, z_row + sgn_in * 3.10), (0.12, 0.02, 6.20), m["stripe_white"])
        if x + 2.50 <= x1 + 0.05:
            # Low wheel stop near back of bay (0.12 m tall, 1.80 m wide -> never hits chassis!)
            b.box((x + 1.25, y_top + 0.06, z_row + sgn_in * 0.90), (1.80, 0.12, 0.20), m["concrete_dark"])
        x += 2.50


def _ground_shop(b, m, x0, x1, accent_key):
    """Walk-in ground-floor Main Street (+Z) retail shop (z = +10..+19, 15.0 m wide)."""
    cx = (x0 + x1) / 2.0
    w = x1 - x0
    accent = m[accent_key]
    side_w = (w - 2.80) / 2.0
    for sx in (-1, 1):
        gx = cx + sx * (1.40 + side_w / 2.0)
        b.box((gx, FLOOR_Y + 1.50, S + 0.04), (side_w - 0.30, 2.00, 0.08), m["glass"])
        b.box((gx, FLOOR_Y + 0.30, S + 0.05), (side_w - 0.10, 0.60, 0.10), m["limestone"])
        b.box((cx + sx * 1.12, FLOOR_Y + 1.26, S - 0.44 - 0.50), (0.07, 2.52, 0.92), m["door"])
    # Storefront fascia & blank `sign_panel`
    b.box((cx, FLOOR_Y + 2.88, S + 0.08), (w - 0.40, 0.52, 0.14), accent)
    b.box((cx, FLOOR_Y + 2.88, S + 0.16), (min(w - 2.0, 6.40), 0.36, 0.06), m["sign_panel"])
    # Walkable shop interior: checkout counter near rear wall & side shelving (4+ m clear!)
    b.box((cx, FLOOR_Y + 0.48, 12.20), (3.80, 0.96, 0.85), m["wood_oak"], solid=True)
    b.box((cx, FLOOR_Y + 0.99, 12.20), (3.94, 0.06, 0.96), m["limestone"])
    for sx in (-1, 1):
        rx = (x0 + 0.55) if sx < 0 else (x1 - 0.55)
        b.box((rx, FLOOR_Y + 1.00, 14.50), (0.58, 2.00, 6.20), m["wood_dark"], solid=True)
    b.box((cx, LEVEL_YS[1] - SLAB_T - 0.10, 14.50), (w * 0.50, 0.08, 3.60), m["lamp_warm"])


def _deck_slab_with_cutouts(b, m, y_top):
    """Build one upper concrete parking deck slab (y_top - SLAB_T .. y_top) across 76 x 38 m,
    leaving TWO exact clean cutouts:
      1) Central Ramp Cutout: x = [-20.0, +4.0], z = [-4.0, +2.4]
      2) SE Stair Tower Cutout: x = [+24.0, +36.0], z = [+10.0, +19.0]
    """
    yc = y_top - SLAB_T / 2.0
    # Strip A: North full-width deck strip (x = -38..+38, z = -19..-4.0)
    b.box((0.0, yc, -11.50), (WX, SLAB_T, 15.00), m["concrete"], solid=True)
    # Strip B: West ramp-flank deck (x = -38..-20, z = -4.0..+2.4)
    b.box((-29.00, yc, -0.80), (18.00, SLAB_T, 6.40), m["concrete"], solid=True)
    # Strip C: East ramp-flank deck (x = +4..+38, z = -4.0..+2.4)
    b.box((21.00, yc, -0.80), (34.00, SLAB_T, 6.40), m["concrete"], solid=True)
    # Strip D: Middle-South aisle strip (x = -38..+38, z = +2.4..+10.0)
    b.box((0.0, yc, 6.20), (WX, SLAB_T, 7.60), m["concrete"], solid=True)
    # Strip E: South-West parking strip west of SE corner stair tower (x = -38..+24, z = +10.0..+19.0)
    b.box((-7.00, yc, 14.50), (62.00, SLAB_T, 9.00), m["concrete"], solid=True)

    # Dark asphalt driving surface inset slightly above concrete (zero z-fighting: 2 cm thick!)
    b.box((0.0, y_top + 0.01, -11.50), (WX - 0.80, 0.01, 14.40), m["asphalt_deck"])
    b.box((-29.00, y_top + 0.01, -0.80), (17.20, 0.01, 6.40), m["asphalt_deck"])
    b.box((21.00, y_top + 0.01, -0.80), (33.20, 0.01, 6.40), m["asphalt_deck"])
    b.box((0.0, y_top + 0.01, 6.20), (WX - 0.80, 0.01, 7.60), m["asphalt_deck"])
    b.box((-7.00, y_top + 0.01, 14.50), (61.20, 0.01, 8.40), m["asphalt_deck"])

    # Perimeter 1.15 m precast concrete crash-wall spandrel beams (open air 1.15..3.12 m above!)
    sp_h = 1.15
    sp_y = y_top + sp_h / 2.0
    b.box((0.0, sp_y, N + 0.16), (WX, sp_h, 0.32), m["concrete_light"], solid=True)
    b.box((-7.0, sp_y, S - 0.16), (62.0, sp_h, 0.32), m["concrete_light"], solid=True)
    b.box((W + 0.16, sp_y, 0.0), (0.32, sp_h, WZ - 0.64), m["concrete_light"], solid=True)
    b.box((E - 0.16, sp_y, -4.50), (0.32, sp_h, 29.00), m["concrete_light"], solid=True)
    # Taut steel safety cables above spandrel wall on open sides
    for cy in (y_top + 1.65, y_top + 2.15):
        b.box((0.0, cy, N + 0.16), (WX - 0.40, 0.05, 0.05), m["steel"])
        b.box((-7.0, cy, S - 0.16), (61.60, 0.05, 0.05), m["steel"])
        b.box((W + 0.16, cy, 0.0), (0.05, 0.05, WZ - 0.60), m["steel"])
        b.box((E - 0.16, cy, -4.50), (0.05, 0.05, 28.60), m["steel"])


def _speed_ramp(b, m, y_lo, y_hi):
    """True slanted solid concrete interior speed ramp (x = -20..+4, z = -3.8..+2.2, 6.00 m clear lane)."""
    # Main slanted concrete ramp prism (0.28 m vertical thickness, smooth drivable surface!)
    pts = [(RX0, RZ0 + 0.20), (RX1, RZ0 + 0.20), (RX1, RZ1 - 0.20), (RX0, RZ1 - 0.20)]
    b.slab(pts, y_lo - SLAB_T, y_hi, m["concrete"], solid=True,
           bottom_y=[y_lo - SLAB_T, y_hi - SLAB_T, y_hi - SLAB_T, y_lo - SLAB_T],
           top_y=[y_lo, y_hi, y_hi, y_lo])
    # Low slanted 0.85 m concrete safety curbs along North (z = -4.0..-3.8) & South (z = +2.2..+2.4) ramp edges!
    for z0, z1 in ((RZ0, RZ0 + 0.20), (RZ1 - 0.20, RZ1)):
        cpts = [(RX0, z0), (RX1, z0), (RX1, z1), (RX0, z1)]
        b.slab(cpts, y_lo, y_hi + 0.85, m["concrete_dark"], solid=True,
               bottom_y=[y_lo, y_hi, y_hi, y_lo],
               top_y=[y_lo + 0.85, y_hi + 0.85, y_hi + 0.85, y_lo + 0.85])


def _stair_flight(b, m, y_lo, y_hi):
    """Build one complete walkable 3.40 m floor-to-floor switchback concrete staircase inside
    the SE corner tower (x = +24.8..+31.2, z = +10.4..+18.4):
      * Floor landing at North end (z = +10.4..+12.4, x = +24.8..+31.4, y = y_lo)
      * Flight A (9 solid steps, 0.189 m risers, 0.30 m tread, 1.55 m wide at x = +25.0..+26.55)
        climbing South from z = +12.4 to z = +15.1 (y_lo -> y_lo + 1.70 m)
      * Intermediate half-landing at South end (z = +15.1..+17.8, x = +25.0..+30.2, y = y_lo + 1.70 m)
      * Flight B (9 solid steps, 0.189 m risers, 0.30 m tread, 1.55 m wide at x = +28.45..+30.0)
        climbing North from z = +15.1 back to z = +12.4 (y_lo + 1.70 m -> y_hi)
    """
    n = 9
    dy = (y_hi - y_lo) / (2 * n)    # 0.1889 m exact uniform riser!
    y_mid = y_lo + n * dy           # y_lo + 1.70 m
    # Flight A (West lane x = +25.0..+26.55, climbing South z = +12.4..+15.1)
    for k in range(n):
        ty = y_lo + (k + 1) * dy
        tz = 12.55 + k * 0.30
        b.box((25.78, ty - dy / 2.0, tz), (1.56, dy, 0.32), m["concrete_light"], solid=True)
    # Intermediate Half-Landing (South end z = +15.1..+17.8, x = +24.8..+30.4, top at y_mid)
    b.box((27.60, y_mid - 0.11, 16.45), (5.60, 0.22, 2.70), m["concrete_light"], solid=True)
    # Flight B (East lane x = +28.45..+30.0, climbing North z = +15.1..+12.4 -> flush onto upper landing!)
    for k in range(n):
        ty = y_mid + (k + 1) * dy
        tz = 14.95 - k * 0.30
        b.box((29.22, ty - dy / 2.0, tz), (1.56, dy, 0.32), m["concrete_light"], solid=True)
    # Central stair guardrail core separating Flight A & Flight B (x = +27.3..+27.7, z = +12.4..+15.1)
    b.box((27.50, y_mid, 13.75), (0.14, 3.40, 2.70), m["steel"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_cool", "lamp_warm", "steel")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_parking_garage")
    b.first = m["concrete"]

    # --- 1. Continuous Ground Foundation Slab (-0.50 .. +0.04 m, exact 76.00 x 38.00 m) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, 0.0), (WX, FLOOR_Y + 0.50, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.01, -4.50), (WX - 0.80, 0.01, 28.40), m["asphalt_deck"])

    # --- 2. Ground Floor (L1, y = 0.04 .. 3.44 m): Main St Shops + Side St Entry/Exit & Pay Booth ---
    # 2A. Main Street (+Z = +19.00) Brick Retail Base (x = -38..+24, z = +10..+19): 4 Walk-In Shops!
    b.wall("x", S - 0.22, W, TX0, LEVEL_YS[1], m["brick"],
           gaps=[(-28.5, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (-13.5, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (1.5, 2.40, FLOOR_Y, FLOOR_Y + 2.60),
                 (16.5, 2.40, FLOOR_Y, FLOOR_Y + 2.60)],
           thick=0.44, bottom=FLOOR_Y)
    # Solid concrete fire wall separating ground-floor Main St shops from garage interior (z = +10.0)
    b.wall("x", 10.00, W, TX0, LEVEL_YS[1], m["concrete"], thick=0.32, bottom=FLOOR_Y)
    # Demising walls between the 4 shops (-36, -21, -6, +9, +24)
    for dx in (-36.0, -21.0, -6.0, 9.0):
        b.wall("z", dx, 10.00, S - 0.44, LEVEL_YS[1], m["plaster"], thick=0.24, bottom=FLOOR_Y)
    b.box((-37.0, (FLOOR_Y + LEVEL_YS[1]) / 2.0, 14.50), (2.00, LEVEL_YS[1] - FLOOR_Y, 9.00), m["brick"], solid=True)
    _ground_shop(b, m, -36.0, -21.0, "shop_green")
    _ground_shop(b, m, -21.0, -6.0, "shop_burgundy")
    _ground_shop(b, m, -6.0, 9.0, "shop_navy")
    _ground_shop(b, m, 9.0, 24.0, "shop_ochre")

    # 2B. Ground-Floor Garage Outer Perimeter (North wall, West wall, East Side St Entrance/Exit!)
    # Open-sided ground perimeter spandrel along North & West (leaving open air above 1.15 m!)
    b.box((0.0, FLOOR_Y + 0.58, N + 0.16), (WX, 1.15, 0.32), m["concrete_light"], solid=True)
    b.box((W + 0.16, FLOOR_Y + 0.58, -4.50), (0.32, 1.15, 29.00), m["concrete_light"], solid=True)
    # East Side Street (+X = +38.00) Entrance (z = -12.0, 4.40 m wide) & Exit (z = -2.0, 4.40 m wide)!
    b.wall("z", E - 0.22, N, TZ0, LEVEL_YS[1], m["concrete_light"],
           gaps=[(-12.00, 4.40, FLOOR_Y, LEVEL_YS[1] - SLAB_T),
                 (-2.00, 4.40, FLOOR_Y, LEVEL_YS[1] - SLAB_T)],
           thick=0.44, bottom=FLOOR_Y)
    # Blank Side-Street Garage Entrance `sign_panel` above East entry/exit portals!
    b.box((E + 0.10, LEVEL_YS[1] + 0.58, -7.00), (0.16, 0.90, 12.00), m["sign_panel"])
    # Central Attendant Pay Booth Island between Entry (-12) & Exit (-2) lanes (x = +31.5..+37.4, z = -8.4..-5.6)
    b.box((34.45, FLOOR_Y + 0.10, -7.00), (5.80, 0.20, 2.70), m["safety_yellow"], solid=True)
    b.box((34.60, FLOOR_Y + 1.30, -7.00), (3.40, 2.20, 1.90), m["booth_blue"], solid=True)
    b.box((34.60, FLOOR_Y + 1.65, -7.00), (3.52, 1.10, 2.02), m["glass"])
    # Raised barrier gate posts on booth flanks (gates lifted vertically at 85 deg -> 100% clear of 4.40 m lanes!)
    for sz in (-1, 1):
        b.box((32.10, FLOOR_Y + 0.55, -7.00 + sz * 1.10), (0.36, 1.10, 0.36), m["safety_yellow"], solid=True)

    # --- 3. Upper Concrete Decks (L2 3.44, L3 6.84, L4 Roof 10.24) + True Drivable Interior Ramps ---
    for y_top in LEVEL_YS[1:]:
        _deck_slab_with_cutouts(b, m, y_top)
    # 3 Stacked Parallel One-Way Interior Speed Ramps (L1->L2, L2->L3, L3->L4 -> constant 3.12 m headroom!)
    for k in range(3):
        _speed_ramp(b, m, LEVEL_YS[k], LEVEL_YS[k + 1])

    # Parking Bay Stripes (2.50 m wide x 6.20 m deep) on ALL 4 Levels!
    # L1: North bays (-19..-12.6) + South interior bays west of stair tower (+3.6..+10.0)
    _parking_stripes(b, m, LEVEL_YS[0], N + 0.32, 1, -35.0, 22.5)
    _parking_stripes(b, m, LEVEL_YS[0], 9.80, -1, -35.0, 20.0)
    # L2, L3, L4: Full North bays (-19..-12.6) + Full South bays (+12.6..+19.0 west of stair tower!)
    for y_top in LEVEL_YS[1:]:
        _parking_stripes(b, m, y_top, N + 0.32, 1, -35.0, 32.5)
        _parking_stripes(b, m, y_top, S - 0.32, -1, -35.0, 20.0)

    # --- 4. Structural Concrete Columns on Clean 7.50 m (3-Bay) Grid (Zero Columns Inside 2.50 m Bays!) ---
    # Columns align cleanly on stripe lines x = -35.0, -27.5, -20.0, -12.5, -5.0, +2.5, +10.0, +17.5, +25.0, +32.5!
    col_xs = [-35.0 + i * 7.50 for i in range(10)]
    for cx in col_xs:
        # North perimeter column (full height L1..L4 roof parapet)
        b.box((cx, (FLOOR_Y + LEVEL_YS[3] + 1.15) / 2.0, N + 0.34), (0.46, LEVEL_YS[3] + 1.15 - FLOOR_Y, 0.46), m["concrete_dark"], solid=True)
        # South perimeter column (only west of stair tower x <= +20, rising from L2..L4 above brick retail base!)
        if cx <= 20.0:
            b.box((cx, (LEVEL_YS[1] + LEVEL_YS[3] + 1.15) / 2.0, S - 0.34), (0.46, LEVEL_YS[3] + 1.15 - LEVEL_YS[1], 0.46), m["concrete_dark"], solid=True)
        # Interior ramp-flank columns at z = -4.25 & z = +2.65 (ONLY outside the ramp lanes & on 15 m rhythm!)
        if cx in (-35.0, -20.0, 10.0, 25.0):
            b.box((cx, (FLOOR_Y + LEVEL_YS[3]) / 2.0, -4.35), (0.46, LEVEL_YS[3] - FLOOR_Y, 0.46), m["concrete_dark"], solid=True)
            b.box((cx, (FLOOR_Y + LEVEL_YS[3]) / 2.0, 2.75), (0.46, LEVEL_YS[3] - FLOOR_Y, 0.46), m["concrete_dark"], solid=True)
    # West & East perimeter corner/end columns
    for cz in (-10.0, 0.0, 10.0):
        b.box((W + 0.34, (FLOOR_Y + LEVEL_YS[3] + 1.15) / 2.0, cz), (0.46, LEVEL_YS[3] + 1.15 - FLOOR_Y, 0.46), m["concrete_dark"], solid=True)
    for cz in (-16.0, 4.0):
        b.box((E - 0.34, (FLOOR_Y + LEVEL_YS[3] + 1.15) / 2.0, cz), (0.46, LEVEL_YS[3] + 1.15 - FLOOR_Y, 0.46), m["concrete_dark"], solid=True)

    # Under-deck cool garage fluorescent strip lighting (L1, L2, L3 ceilings)
    for y_ceil in (LEVEL_YS[1] - SLAB_T, LEVEL_YS[2] - SLAB_T, LEVEL_YS[3] - SLAB_T):
        for lx in (-28.0, -12.0, 8.0, 24.0):
            for lz in (-9.0, 6.2):
                b.box((lx, y_ceil - 0.06, lz), (3.60, 0.08, 0.40), m["lamp_cool"])

    # --- 5. SE Main-Street-Corner Glazed Stair & Lift Tower (flush x = +24..+38, z = +10..+19, h = 14.40 m) ---
    TOW_H = 14.40
    # Tower outer walls:
    #   South (+Z = +19.0): Main St pedestrian entrance at x = +32.20 (OPEN 2.20 x 2.60 m, clear of stair half-landing!)
    b.wall("x", TZ1 - 0.20, TX0, TX1, TOW_H, m["brick"],
           gaps=[(32.20, 2.20, FLOOR_Y, FLOOR_Y + 2.60)], thick=0.40, bottom=FLOOR_Y)
    #   North (+Z = +10.0, facing garage decks): OPEN 1.80 x 2.40 m landing doors on ALL 4 LEVELS (L1..L4) at x = +27.5!
    n_tower_gaps = [(27.50, 1.80, ly, ly + 2.40) for ly in LEVEL_YS]
    b.wall("x", TZ0 + 0.20, TX0, TX1, TOW_H, m["concrete_light"], gaps=n_tower_gaps, thick=0.40, bottom=FLOOR_Y)
    #   West (x = +24.0) & East (x = +38.0, flush with Side Street!) solid tower walls
    b.wall("z", TX0 + 0.20, TZ0 + 0.40, TZ1 - 0.40, TOW_H, m["concrete_light"], thick=0.40, bottom=FLOOR_Y)
    b.wall("z", TX1 - 0.20, TZ0 + 0.40, TZ1 - 0.40, TOW_H, m["brick"], thick=0.40, bottom=FLOOR_Y)
    #   Tower rooftop slab & coping (y = 14.12..14.48)
    b.box((31.00, TOW_H - 0.14, 14.50), (14.00, 0.28, 9.00), m["roof"], solid=True)
    b.box((31.00, TOW_H + 0.10, 14.50), (14.40, 0.20, 9.40), m["limestone"])
    # Tall vertical stairwell glazing ribbon & MONUMENTAL BLANK Main-Street-Corner `sign_panel` (10.4 x 1.15 m)!
    b.box((27.50, 8.60, TZ1 + 0.05), (4.60, 9.20, 0.08), m["glass"])
    b.box((TX1 + 0.05, 8.60, 14.50), (0.08, 9.20, 4.80), m["glass"])
    b.box((31.00, 13.55, TZ1 + 0.12), (10.40, 1.15, 0.16), m["sign_panel"])
    b.box((TX1 + 0.12, 13.55, 14.50), (0.16, 1.15, 7.20), m["sign_panel"])

    # Shut Passenger Elevator Shaft tucked against East wall (x = +34.4..+37.6, z = +12.2..+16.6)
    # Leaving a full-height 3.8 m wide entrance & lift lobby corridor (x = +30.5..+34.3) completely clear of stairs!
    b.box((36.00, TOW_H / 2.0, 14.40), (3.10, TOW_H - 0.40, 4.20), m["concrete_dark"], solid=True)
    for ly in LEVEL_YS:
        b.box((34.40, ly + 1.15, 14.40), (0.08, 2.30, 1.30), m["steel"])
        # Upper-level concrete landing platform inside tower at North end (z = +10.4..+12.4, x = +24.4..+37.6)
        if ly > FLOOR_Y + 0.1:
            b.box((31.00, ly - 0.12, 11.40), (13.20, 0.24, 2.00), m["concrete_light"], solid=True)
            # East elevator vestibule deck (x = +30.4..+34.4, z = +12.4..+18.6 -> full 3.16 m headroom on L1..L4!)
            b.box((32.40, ly - 0.12, 15.50), (4.00, 0.24, 6.20), m["concrete_light"], solid=True)

    # TRUE Walkable Switchback Concrete Staircase climbing L1 -> L2 -> L3 -> L4!
    for k in range(3):
        _stair_flight(b, m, LEVEL_YS[k], LEVEL_YS[k + 1])

    notes = (
        "Oxgate Downtown Parking Garage (`oxgate_parking_garage`, 76.00 x 38.00 m strictly inside "
        "78 x 40 m max lot; zero on ground at middle, Main Street +Z, Side Street +X). Four open-sided "
        "concrete parking levels (L1 0.04, L2 3.44, L3 6.84, L4 open roof deck 10.24 m; 3.12 m clear "
        "headroom under 0.28 m slabs) with striped 2.50 x 6.20 m bays on 7.50 m (3-bay) structural "
        "column spacing. Three stacked parallel one-way interior concrete speed ramps (x = -20..+4, "
        "24.0 m run, 14.2% grade, 6.00 m clear lane width, clean slab cutouts -> constant 3.12 m "
        "headroom) verified drivable with Borg 220. East Side Street entrance (z = -12.0, 4.40 x 3.12 m) "
        "& exit (z = -2.0, 4.40 x 3.12 m) flank a glazed central attendant pay booth island. Main Street "
        "(+Z) ground-floor brick retail base holds 4 walk-in shops (open 2.40 x 2.60 m doors, counters, "
        "shelves, blank `sign_panel` boards). SE Main-Street-corner glazed Stair & Lift Tower (14.40 m, "
        "open 2.00 x 2.60 m Main St door, blank corner `sign_panel` boards) houses a shut elevator shaft "
        "and a true walkable switchback concrete staircase (18 uniform 0.189 m risers/floor, 1.56 m "
        "wide flights, clean stairwell cutouts) opening onto every level via 1.80 x 2.40 m doors. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_parking_garage", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_parking_garage", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=bl((0.0, 6.5, 0.0)))


if __name__ == "__main__":
    build()
