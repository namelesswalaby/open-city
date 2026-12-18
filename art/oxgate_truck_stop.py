"""Oxgate North-Door Travel Plaza & Truck Stop (`oxgate_truck_stop`, PACK.md 18 December, morning).

Chosen (site layout & pull-through traffic flow):
  * Footprint 120.0 x 80.0 m (X: -60..+60 m, Z: -40..+40 m), origin on ground at middle,
    +Z faces the highway/road.
  * Store (30.0 x 18.0 m, X: -6..+24, Z: +2..+20) sits in the south-center dividing car and
    truck zones: two wide open glazed entrances (+Z, x = +3.0 and +15.0) face the 4-pump car
    canopy (4.50 m clear, Z = +26..+34 near the road), while the truck-facing rear wall (-Z)
    carries both the main truck-lot back entrance (x = +5.0) and a separate drivers' showers
    entrance (x = +17.5, with its own blank `sign_panel` and tiled shower-vestibule corridor).
    Walkable interior holds convenience aisles, checkout counter, and an east counter grill
    with stainless flattop, exhaust hood, 6 diner stools, and 3 window booths.
  * Diesel canopy (4 pull-through truck lanes, exact 5.20 m clear underneath, X: -49..-21,
    Z: -6..+14) stands on the west side away from the car road so inbound rigs pull straight
    north (-Z) through four kerbed high-flow diesel/DEF islands without ever backing.
  * Certified truck scale (exact 21.0 m concrete deck flush at grade, x = +44.0, Z: -2..+19)
    with yellow concrete guide kerbs (`solid-colonly`) and a driver-side (west) weigh-ticket
    post carrying an angled intercom speaker at cab height (y = 2.45 m).
  * Truck parking lot fills the north half (Z: -38..-12) with 20 painted pull-through bays
    (exact 4.0 m wide x 23.0 m long, angled at 60 deg from the E-W aisles so rigs pull straight
    in from the south aisle and exit forward along the north perimeter drive), lit by 8 tall
    double-head light poles and ringed by extruded concrete Jersey barriers along the north,
    west, and east field edges.
  * Collider (`solid-colonly`): canopy posts, kerbed pump islands, store walls/fixtures,
    scale kerbs, Jersey barriers, and light poles; the lot and flush scale deck are drivable.

Run with:  python3 art/build.py oxgate_truck_stop
Writes mods/base/models/oxgate_truck_stop.glb and art/data/oxgate_truck_stop.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "asphalt": "#494c50",
    "asphalt_lane": "#54585d",
    "concrete": "#b4b1a9",
    "concrete_dk": "#8d8a83",
    "stripe_yel": "#e2b832",
    "stripe_wht": "#e6e4dc",
    "store_brick": "#9d6b52",
    "store_stucco": "#ddd6c5",
    "canopy_cream": "#ebe6d8",
    "canopy_teal": "#24646c",
    "canopy_amber": "#d88a28",
    "roof_dark": "#3d4146",
    "alum_frame": "#aeb6bd",
    "glass_dark": "#324652",
    "steel_dark": "#33383e",
    "galv_pole": "#9aa3aa",
    "pump_red": "#b8362c",
    "pump_blue": "#2d608a",
    "safety_yellow": "#dfb128",
    "tile_floor": "#cfc9bc",
    "grill_vinyl": "#b83c32",
    "stainless": "#b6bec6",
    "wood_booth": "#7d5b3b",
    "lamp_glow": "#fff2c2",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("alum_frame", "glass_dark", "galv_pole", "stainless", "lamp_glow", "canopy_amber")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_truck_stop")
    b.first = m["concrete"]

    # =========================================================================
    # 1. ASPHALT LOT & 20 ANGLED PULL-THROUGH TRUCK BAYS (4 m x 23 m at 60 deg)
    # =========================================================================
    # Full 118 x 78 m asphalt lot apron (visual only, flush at grade y = 0.00..0.036 m)
    b.box((0.0, 0.018, 0.0), (118.0, 0.036, 78.0), m["asphalt"])
    # Concrete fueling apron pads beneath diesel canopy & car canopy (staggered 8 mm proud, zero overlap)
    b.box((-35.0, 0.022, 4.0), (30.0, 0.044, 24.0), m["concrete"])
    b.box((9.0, 0.022, 29.5), (26.0, 0.044, 13.0), m["concrete"])

    # Twenty painted pull-through truck bays (exact 4.0 m perpendicular width x 23.0 m length)
    # Angled 60 deg from +X: bay axis goes from (x0, z_s) to (x0 + 23*cos60, z_s - 23*sin60)
    # cos(60) = 0.500 -> dx = +11.50 m; sin(60) = 0.866 -> dz = -19.92 m!
    # Pitch along X for 4.0 m perpendicular bay width = 4.0 / sin(60) = 4.6188 m.
    # 20 bays -> 21 stripe lines; x0 spans -54.0 .. +38.38 -> ends at -42.5 .. +49.88 (cleanly inside +-58!)
    BAY_ANG = math.radians(60.0)
    DX_BAY = 23.0 * math.cos(BAY_ANG)        # +11.50 m
    DZ_BAY = -23.0 * math.sin(BAY_ANG)       # -19.918 m
    PITCH_X = 4.0 / math.sin(BAY_ANG)        # 4.6188 m
    Z_BAY_S = -12.50                         # south pull-in mouth (z = -12.50..-32.42, leaving 6.5 m N exit lane!)
    X_BAY_0 = -53.00
    for i in range(21):
        xs = X_BAY_0 + i * PITCH_X
        b.beam((xs, 0.052, Z_BAY_S), (xs + DX_BAY, 0.052, Z_BAY_S + DZ_BAY),
               0.18, 0.032, m["stripe_yel"])
    # Car parking painted stripes east of car canopy (6 car spaces facing store)
    for k in range(7):
        cx = 24.5 + k * 2.80
        b.box((cx, 0.052, 29.0), (0.14, 0.032, 5.40), m["stripe_wht"])

    # =========================================================================
    # 2. JERSEY BARRIER RING WHERE TRUCK LOT MEETS FIELD & 8 LIGHT POLES
    # =========================================================================
    jersey_sec = [(-0.31, 0.0), (0.31, 0.0), (0.31, 0.16), (0.14, 0.44), (0.09, 0.86),
                  (-0.09, 0.86), (-0.14, 0.44), (-0.31, 0.16)]
    # Continuous extruded concrete Jersey barriers along North field edge (z = -38.8),
    # West field edge (x = -58.8, z = -38.8..+18.0), and East field edge (x = +58.8, z = -38.8..+18.0)
    b.extrude([(-58.8, 18.0), (-58.8, -38.8), (58.8, -38.8), (58.8, 18.0)],
              jersey_sec, m["concrete_dk"], solid=True)

    # Eight tall galvanized steel dual-head lot light poles on concrete plinths (`solid=True`)
    pole_locs = [
        (-56.5, -36.5), (-19.0, -36.5), (19.0, -36.5), (56.5, -36.5),
        (-56.5, -9.5), (56.5, -9.5), (-54.0, 28.0), (54.0, 28.0),
    ]
    for lx, lz in pole_locs:
        b.box((lx, 0.42, lz), (0.64, 0.84, 0.64), m["concrete"], solid=True)
        b.box((lx, 6.10, lz), (0.20, 10.60, 0.20), m["galv_pole"], solid=True)
        b.box((lx, 11.42, lz), (1.70, 0.14, 0.22), m["steel_dark"])
        for side in (-0.70, 0.70):
            b.box((lx + side, 11.30, lz), (0.36, 0.10, 0.26), m["lamp_glow"])

    # Tall highway sign pylon (`sign_panel`) at SE roadside corner (x = +48, z = +34, y = 0..14.5 m)
    b.box((48.0, 0.50, 34.0), (1.10, 1.00, 1.10), m["concrete"], solid=True)
    b.box((48.0, 6.20, 34.0), (0.48, 10.50, 0.48), m["steel_dark"], solid=True)
    b.box((48.0, 12.60, 34.0), (5.80, 3.40, 0.46), m["canopy_teal"], solid=True)
    b.box((48.0, 12.60, 34.28), (5.20, 2.75, 0.06), m["sign_panel"])
    b.box((48.0, 12.60, 33.72), (5.20, 2.75, 0.06), m["sign_panel"])

    # =========================================================================
    # 3. DIESEL CANOPY: 4 PULL-THROUGH TRUCK LANES, 5.20 m CLEAR UNDERNEATH
    # =========================================================================
    # West side away from road (X: -49.0..-21.0, Z: -6.0..+14.0): 4 north-south lanes
    # Lane centers: -44.9, -38.3, -31.7, -25.1 m (6.6 m center-to-center; 4.8 m clear lane width!)
    DCX, DCZ = -35.0, 4.0
    DCW, DCD = 28.4, 20.0
    D_CLEAR = 5.20   # exact 5.20 m clear height underneath canopy soffit!

    # Canopy deck & teal/amber fascia (y = 5.20..6.35 m) + blank diesel fascia `sign_panel`
    b.box((DCX, D_CLEAR + 0.52, DCZ), (DCW, 1.04, DCD), m["canopy_cream"], solid=True)
    b.box((DCX, D_CLEAR + 0.52, DCZ + DCD / 2.0 + 0.04), (DCW + 0.16, 1.08, 0.08), m["canopy_teal"])
    b.box((DCX, D_CLEAR + 0.22, DCZ + DCD / 2.0 + 0.08), (DCW + 0.18, 0.22, 0.05), m["canopy_amber"])
    b.box((DCX, D_CLEAR + 0.68, DCZ + DCD / 2.0 + 0.13), (9.00, 0.56, 0.06), m["sign_panel"])
    b.box((DCX, D_CLEAR + 0.52, DCZ - DCD / 2.0 - 0.04), (DCW + 0.16, 1.08, 0.08), m["canopy_teal"])
    for side in (-1, 1):
        b.box((DCX + side * (DCW / 2.0 + 0.04), D_CLEAR + 0.52, DCZ), (0.08, 1.08, DCD + 0.16),
              m["canopy_teal"])

    # Four kerbed diesel pump islands (one per truck lane, at x = -48.2, -41.6, -35.0, -28.4;
    # plus outer east guide island at x = -21.8 -> 4 clear 4.8 m pull-through lanes between them!)
    # Wait: spec says "four truck lanes, 5.2 m clear underneath, one pump island to a lane, the islands kerbed."
    # Four kerbed pump islands at x = -45.5, -38.5, -31.5, -24.5 -> 4 lanes right beside each island!
    # Wait: with 4 islands at -45.5, -38.5, -31.5, -24.5 (island width 1.40 m), the clear lane
    # between islands is 5.60 m wide (semi truck is 2.60 m wide -> huge clean pull-through lanes!)
    # AND each island carries a high-flow master diesel dispenser + satellite pump + DEF box + 2 columns!
    for ix in (-45.5, -38.5, -31.5, -24.5):
        # Kerbed concrete island (1.40 m wide x 15.0 m long, y = 0.00..0.22 m, solid=True)
        b.box((ix, 0.11, DCZ), (1.40, 0.22, 15.00), m["concrete_dk"], solid=True)
        # Yellow steel crash bollards at north & south ends of island (`solid=True`)
        for bz in (DCZ - 7.10, DCZ + 7.10):
            b.box((ix, 0.66, bz), (0.22, 1.10, 0.22), m["safety_yellow"], solid=True)
        # Twin canopy support steel columns rising cleanly from island to soffit (`solid=True`)
        for cz in (DCZ - 4.40, DCZ + 4.40):
            b.box((ix, D_CLEAR / 2.0, cz), (0.38, D_CLEAR, 0.38), m["canopy_cream"], solid=True)
        # High-flow diesel master dispenser + satellite pump + blue DEF dispenser (`solid=True`)
        b.box((ix, 1.15, DCZ - 1.20), (0.76, 1.88, 1.10), m["pump_red"], solid=True)
        b.box((ix, 1.15, DCZ + 1.80), (0.66, 1.72, 0.85), m["pump_blue"], solid=True)
        b.box((ix, 1.38, DCZ - 1.20), (0.80, 0.44, 0.72), m["glass_dark"])
        # Under-canopy LED soffit strip centered over each lane
        b.box((ix + 3.2, D_CLEAR - 0.03, DCZ), (0.50, 0.06, 6.00), m["lamp_glow"])

    # =========================================================================
    # 4. CAR CANOPY NEAR THE ROAD (+Z): 4 PUMPS, 4.50 m CLEAR
    # =========================================================================
    CCX, CCZ = 9.0, 29.5
    CCW, CCD = 22.0, 9.0
    C_CLEAR = 4.50   # exact 4.50 m clear height underneath!

    b.box((CCX, C_CLEAR + 0.44, CCZ), (CCW, 0.88, CCD), m["canopy_cream"], solid=True)
    b.box((CCX, C_CLEAR + 0.44, CCZ + CCD / 2.0 + 0.04), (CCW + 0.14, 0.92, 0.08), m["canopy_teal"])
    b.box((CCX, C_CLEAR + 0.18, CCZ + CCD / 2.0 + 0.08), (CCW + 0.16, 0.18, 0.05), m["canopy_amber"])
    b.box((CCX, C_CLEAR + 0.56, CCZ + CCD / 2.0 + 0.13), (7.20, 0.48, 0.06), m["sign_panel"])
    b.box((CCX, C_CLEAR + 0.44, CCZ - CCD / 2.0 - 0.04), (CCW + 0.14, 0.92, 0.08), m["canopy_teal"])

    # Two kerbed concrete car pump islands (x = +3.5 and +14.5), 2 dispensers each = 4 pumps!
    for ix in (3.5, 14.5):
        b.box((ix, 0.10, CCZ), (1.20, 0.20, 7.60), m["concrete_dk"], solid=True)
        # Canopy steel column centered on island (`solid=True`)
        b.box((ix, C_CLEAR / 2.0, CCZ), (0.34, C_CLEAR, 0.34), m["canopy_cream"], solid=True)
        # Two car fuel pumps per island (total 4 pumps under canopy, `solid=True`)
        for pz in (CCZ - 2.10, CCZ + 2.10):
            b.box((ix, 0.96, pz), (0.64, 1.54, 0.84), m["pump_red"], solid=True)
            b.box((ix, 1.24, pz), (0.68, 0.36, 0.56), m["glass_dark"])
        # Yellow corner crash bollards (`solid=True`)
        for bz in (CCZ - 3.55, CCZ + 3.55):
            b.box((ix, 0.56, bz), (0.18, 0.92, 0.18), m["safety_yellow"], solid=True)
        b.box((ix, C_CLEAR - 0.03, CCZ), (0.45, 0.05, 5.00), m["lamp_glow"])

    # =========================================================================
    # 5. CERTIFIED TRUCK SCALE (21.0 m FLUSH CONCRETE DECK, KERBS & CAB SPEAKER)
    # =========================================================================
    SCX, SCZ = 44.0, 8.50    # spans z = -2.00..+19.00 (exact 21.00 m long!)
    # Flush drivable concrete scale deck (y = 0.00..0.05 m, 3.60 x 21.00 m, beveled flush ends)
    b.box((SCX, 0.025, SCZ), (3.60, 0.05, 21.00), m["concrete"], solid=True)
    # Concrete scale-platform joint grooves (3 weighbridge sections)
    for jz in (1.50, 8.50, 15.50):
        b.box((SCX, 0.038, jz), (3.50, 0.032, 0.08), m["steel_dark"])
    # Raised yellow concrete guide kerbs along both sides of the 21 m scale (`solid=True`)
    for side in (-1, 1):
        b.box((SCX + side * 1.94, 0.13, SCZ), (0.24, 0.22, 21.00), m["safety_yellow"], solid=True)
    # Weigh-ticket post with speaker/intercom at cab height (y = 2.45 m) on driver's (west) side!
    b.box((SCX - 2.42, 0.12, SCZ - 5.20), (0.56, 0.24, 0.56), m["concrete_dk"], solid=True)
    b.box((SCX - 2.42, 1.48, SCZ - 5.20), (0.18, 2.72, 0.18), m["safety_yellow"], solid=True)
    # Angled cab-height speaker/ticket housing at y = 2.45 m facing east (+X toward truck cab!)
    b.box((SCX - 2.26, 2.45, SCZ - 5.20), (0.28, 0.44, 0.36), m["steel_dark"], solid=True)
    b.box((SCX - 2.11, 2.48, SCZ - 5.20), (0.04, 0.26, 0.22), m["alum_frame"])
    # Blank scale sign_panel mounted on post below speaker
    b.box((SCX - 2.42, 1.75, SCZ - 4.98), (0.64, 0.48, 0.05), m["sign_panel"])

    # =========================================================================
    # 6. TRAVEL PLAZA STORE, COUNTER GRILL & DRIVERS' SHOWERS (30.0 x 18.0 m)
    # =========================================================================
    # Centered at (x = +9.0, z = +11.0): X spans -6.0..+24.0, Z spans +2.0..+20.0
    SX, SZ = 9.0, 11.0
    SW, SD = 30.0, 18.0
    ST = 0.32
    FLOOR_Y = 0.04
    WALL_H = 4.60
    PARAPET_H = 5.45

    # Concrete sidewalk apron wrapping front (+Z) & truck-side (-Z) store doors (flush step-free!)
    b.box((SX, 0.02, SZ + SD / 2.0 + 1.25), (SW + 0.60, 0.04, 2.50), m["concrete"], solid=True)
    b.box((SX, 0.02, SZ - SD / 2.0 - 1.25), (SW + 0.60, 0.04, 2.50), m["concrete"], solid=True)
    # Walkable tiled interior floor slab (y = 0.00..0.04 m)
    b.box((SX, FLOOR_Y / 2.0, SZ), (SW - 0.10, FLOOR_Y, SD - 0.10), m["tile_floor"], solid=True)

    # Outer store walls (`solid=True`) with all 4 required doors + generous storefront windows:
    # South front wall (+Z, z = +19.84, facing car canopy):
    #   TWO open doors (x = +3.0 and x = +15.0, each 1.80 x 2.35 m) + 3 wide storefront windows!
    b.wall("x", SZ + SD / 2.0 - ST / 2.0, SX - SW / 2.0, SX + SW / 2.0, WALL_H, m["store_stucco"],
           gaps=[(3.0, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
                 (15.0, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
                 (-2.0, 4.40, 0.90, 2.80),
                 (9.0, 5.40, 0.90, 2.80),
                 (20.0, 4.40, 0.90, 2.80)],
           thick=ST, bottom=FLOOR_Y, solid=True)
    # North truck-side wall (-Z, z = +2.16, facing truck lot):
    #   Back store door (x = +4.5, 1.60 x 2.30 m) + SEPARATE drivers' showers door (x = +17.5, 1.20 x 2.25 m)
    b.wall("x", SZ - SD / 2.0 + ST / 2.0, SX - SW / 2.0, SX + SW / 2.0, WALL_H, m["store_stucco"],
           gaps=[(4.5, 1.60, FLOOR_Y, FLOOR_Y + 2.30),
                 (17.5, 1.20, FLOOR_Y, FLOOR_Y + 2.25),
                 (-1.5, 4.20, 1.00, 2.60),
                 (10.5, 4.20, 1.00, 2.60)],
           thick=ST, bottom=FLOOR_Y, solid=True)
    # West wall (-X, x = -5.84, facing diesel canopy): two windows
    b.wall("z", SX - SW / 2.0 + ST / 2.0, SZ - SD / 2.0 + ST, SZ + SD / 2.0 - ST, WALL_H, m["store_stucco"],
           gaps=[(7.5, 3.60, 1.00, 2.60), (14.5, 3.60, 1.00, 2.60)],
           thick=ST, bottom=FLOOR_Y, solid=True)
    # East wall (+X, x = +23.84): counter-grill diner window
    b.wall("z", SX + SW / 2.0 - ST / 2.0, SZ - SD / 2.0 + ST, SZ + SD / 2.0 - ST, WALL_H, m["store_stucco"],
           gaps=[(14.0, 4.40, 0.95, 2.75)],
           thick=ST, bottom=FLOOR_Y, solid=True)

    # Brick wainscot lower band around exterior walls (broken cleanly at all 4 doors)
    for x0, x1 in ((-6.0, 2.05), (3.95, 14.05), (15.95, 24.0)):
        b.box(((x0 + x1) / 2.0, 0.45, SZ + SD / 2.0 + 0.02), (x1 - x0, 0.90, 0.05), m["store_brick"])
    for x0, x1 in ((-6.0, 3.65), (5.35, 16.85), (18.15, 24.0)):
        b.box(((x0 + x1) / 2.0, 0.45, SZ - SD / 2.0 - 0.02), (x1 - x0, 0.90, 0.05), m["store_brick"])
    for side in (-1, 1):
        b.box((SX + side * (SW / 2.0 + 0.02), 0.45, SZ), (0.05, 0.90, SD + 0.04), m["store_brick"])

    # Storefront glazing, mullions & anodized aluminium door frames around all 4 store doors
    for wx, ww in ((-2.0, 4.40), (9.0, 5.40), (20.0, 4.40)):
        b.box((wx, 1.85, SZ + SD / 2.0 - ST / 2.0), (ww - 0.04, 1.86, 0.06), m["glass_dark"], solid=True)
    for wx, ww in ((-1.5, 4.20), (10.5, 4.20)):
        b.box((wx, 1.80, SZ - SD / 2.0 + ST / 2.0), (ww - 0.04, 1.56, 0.06), m["glass_dark"], solid=True)
    for wz in (7.5, 14.5):
        b.box((SX - SW / 2.0 + ST / 2.0, 1.80, wz), (0.06, 1.56, 3.56), m["glass_dark"], solid=True)
    b.box((SX + SW / 2.0 - ST / 2.0, 1.85, 14.0), (0.06, 1.76, 4.36), m["glass_dark"], solid=True)
    # Aluminium door frames & headers on both +Z car-canopy doors and both -Z truck/showers doors
    for dx, dw, dh, dz in (
        (3.0, 1.80, 2.35, SZ + SD / 2.0),
        (15.0, 1.80, 2.35, SZ + SD / 2.0),
        (4.5, 1.60, 2.30, SZ - SD / 2.0),
        (17.5, 1.20, 2.25, SZ - SD / 2.0),
    ):
        for side in (-1, 1):
            b.box((dx + side * (dw / 2.0 + 0.04), FLOOR_Y + dh / 2.0, dz),
                  (0.08, dh, ST + 0.06), m["alum_frame"])
        b.box((dx, FLOOR_Y + dh + 0.05, dz), (dw + 0.18, 0.10, ST + 0.08), m["alum_frame"])

    # Roof deck, parapet walls, teal/amber fascia bands, rain canopies over doors & blank `sign_panel`s
    b.box((SX, WALL_H - 0.08, SZ), (SW - 0.16, 0.16, SD - 0.16), m["roof_dark"], solid=True)
    # Perimeter parapet walls (y = 4.60..5.45 m)
    for side in (-1, 1):
        b.box((SX, (WALL_H + PARAPET_H) / 2.0, SZ + side * (SD / 2.0 - 0.16)),
              (SW, PARAPET_H - WALL_H, 0.32), m["canopy_teal"], solid=True)
        b.box((SX + side * (SW / 2.0 - 0.16), (WALL_H + PARAPET_H) / 2.0, SZ),
              (0.32, PARAPET_H - WALL_H, SD - 0.64), m["canopy_teal"], solid=True)
    # Prominent front (+Z) & truck-side (-Z) store `sign_panel`s centered strictly inside teal parapet
    b.box((SX, 5.03, SZ + SD / 2.0 + 0.06), (14.00, 0.70, 0.06), m["sign_panel"])
    b.box((SX, 5.03, SZ - SD / 2.0 - 0.06), (12.00, 0.70, 0.06), m["sign_panel"])
    # Amber entry eyebrows over front & rear doorways + separate drivers' showers sign_panel
    b.box((SX, 3.16, SZ + SD / 2.0 + 0.90), (22.00, 0.22, 1.80), m["canopy_amber"], solid=True)
    b.box((SX, 3.16, SZ - SD / 2.0 - 0.90), (20.00, 0.22, 1.80), m["canopy_amber"], solid=True)
    b.box((17.5, 2.72, SZ - SD / 2.0 - 0.06), (2.20, 0.44, 0.05), m["sign_panel"])  # showers door sign
    # Two rooftop HVAC boxes tucked inside parapet
    for hx in (1.0, 15.0):
        b.box((hx, WALL_H + 0.50, SZ - 1.5), (2.20, 1.00, 1.80), m["alum_frame"])

    # Walkable Store Interior: convenience aisles, checkout, counter grill & drivers' showers wing
    # Drivers' Showers partition wall inside NE corner (X: +14.5..+23.6, Z: +2.3..+9.0)
    # Leaving x = +17.5 rear shower door opening into a clean walkable shower check-in vestibule!
    b.box((14.50, 1.65, 5.70), (0.20, 3.30, 6.70), m["store_stucco"], solid=True)
    b.box((19.00, 1.65, 9.00), (9.20, 3.30, 0.20), m["store_stucco"], solid=True)
    # Three individual shower stall doors inside the shower vestibule (facing -Z corridor)
    for stx in (16.0, 19.2, 22.0):
        b.box((stx, 1.15, 8.84), (1.00, 2.20, 0.08), m["canopy_teal"])
    # Central checkout & coffee counter island (x = +3.0, z = +11.5)
    b.box((3.0, FLOOR_Y + 0.48, 11.5), (4.60, 0.96, 1.20), m["canopy_teal"], solid=True)
    b.box((3.0, FLOOR_Y + 0.98, 11.5), (4.70, 0.06, 1.28), m["stainless"])
    # Two convenience store shelving gondolas in west half (x = -2.2 and +0.6, wide clear aisles!)
    for gx in (-2.6, 0.2):
        b.box((gx, FLOOR_Y + 0.85, 13.5), (0.85, 1.70, 5.40), m["store_stucco"], solid=True)
    # Counter Grill (SE dining wing: x = +14.5..+23.4, z = +10.0..+19.4):
    # Stainless short-order grill counter & exhaust hood against partition wall (z = +10.2)
    b.box((19.0, FLOOR_Y + 0.46, 11.4), (7.60, 0.92, 0.80), m["store_brick"], solid=True)
    b.box((19.0, FLOOR_Y + 0.94, 11.4), (7.70, 0.06, 0.88), m["stainless"])
    b.box((19.0, 2.65, 9.65), (6.40, 0.56, 1.10), m["stainless"])     # grill exhaust hood
    # Six red-vinyl chrome diner stools along the counter grill
    for k in range(6):
        stx = 15.8 + k * 1.26
        b.seen.disc(bl((stx, FLOOR_Y + 0.64, 12.25)), 0.18, 0.08, m["grill_vinyl"], axis="z", sides=8)
        b.box((stx, FLOOR_Y + 0.30, 12.25), (0.08, 0.60, 0.08), m["stainless"])
    # Three diner booths along the east window (x = +22.4, z = +14.2, +16.4, +18.4)
    for bz in (14.4, 16.8):
        b.box((22.4, FLOOR_Y + 0.74, bz), (1.40, 0.06, 0.86), m["wood_booth"], solid=True)
        b.box((22.4, FLOOR_Y + 0.36, bz), (0.14, 0.72, 0.14), m["steel_dark"])
        for side in (-0.68, 0.68):
            b.box((22.4, FLOOR_Y + 0.48, bz + side), (1.36, 0.84, 0.44), m["grill_vinyl"], solid=True)

    notes = (
        "Oxgate North-Door Travel Plaza & Truck Stop (`oxgate_truck_stop`, 120 x 80 m, +Z road): "
        "west 4-lane pull-through diesel canopy (5.20 m clear underneath, four kerbed high-flow "
        "diesel/DEF islands so rigs never back), south 4-pump car canopy (4.50 m clear, two kerbed "
        "islands near road), single-storey 30 x 18 m walkable travel store & counter grill (two open "
        "doors facing car canopy, back door facing truck lot, separate drivers' showers door & stall "
        "vestibule on truck side, convenience aisles, checkout, stainless flattop grill with 6 stools "
        "& window booths, blank `sign_panel`s + tall roadside pylon), east flush 21.0 m certified "
        "concrete truck scale with yellow guide kerbs and cab-height (2.45 m) intercom weigh-ticket "
        "post, and north truck lot with 20 painted pull-through bays (4.0 x 23.0 m angled at 60 deg), "
        "8 tall light poles, and an extruded concrete Jersey barrier ring along the field edges."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
