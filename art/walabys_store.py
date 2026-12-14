"""Walaby's Road Stop Flagship Store (Exit 204) — original walk-in roadside travel center.

Target footprint: 96.0 m wide (X: -48..+48) x 76.0 m deep (Z: -38..+38), floor-centred at Y = 0.
Local game axes (via art/lib/oc_game.py): +X east, +Y up, +Z front.
On site, rotate 180 deg around +Y so local +Z front faces site north (-Z) toward the forecourt.

Palette matches reference/walabys_exit204_wide_raw.jpg and reference/canopy.txt:
  maroon #5c161e, gold #e5a428, cream #f2eadc, sandstone #d6c7ae, charcoal #2d2b2e,
  steel #68707a, concrete #9a9892, floor_tile #cfc7b8, glass #56798f, oak #9e6e42,
  stainless #b5bcc2, terracotta #b64b2e, roof_slate #464b52, lamp #fff5dc.
No posters, no baked cars, no people, no duplicate fuel canopies or pumps.

Walkable routes & doorways (all clear for 0.45 m radius x 1.8 m height capsule):
  - Front Entrance (Z = +36.0, X = -18.0): 5.6 m wide x 3.4 m high -> Concourse -> Retail / Tills
  - Front Exit     (Z = +36.0, X = +18.0): 5.6 m wide x 3.4 m high -> Concourse -> Forecourt
  - Restroom Entry (Z = -14.0, X = -32.0): 4.4 m wide x 3.2 m high -> West & East Restroom Bays (2.6 m doors)
  - Staff Pass     (Z = -14.0, X = +4.0):  3.2 m wide x 3.2 m high -> Back-of-House / Loading Zone
  - Rear Dock West (Z = -36.0, X = +16.0): 4.4 m wide x 4.2 m high -> Rear Service Apron
  - Rear Dock East (Z = -36.0, X = +32.0): 4.4 m wide x 4.2 m high -> Rear Service Apron
  - East Staff Door(X = +48.0, Z = -26.0): 2.4 m wide x 2.8 m high -> East Local Service Road

Suggested runtime LIGHTS (local game coords X, Y, Z):
  LIGHTS = [
      ("entrance_canopy", (-18.0, 4.8, 37.0), "#fff5dc", 14.0),
      ("exit_canopy",     ( 18.0, 4.8, 37.0), "#fff5dc", 14.0),
      ("concourse_mid",   (  0.0, 6.6, 26.0), "#fff5dc", 18.0),
      ("jerky_bar",       ( -4.0, 6.6,  4.0), "#ffe8c0", 16.0),
      ("taco_counter",    ( 26.0, 6.6,  4.0), "#ffe0b2", 16.0),
      ("retail_west",     (-30.0, 6.6,  4.0), "#fff5dc", 16.0),
      ("restroom_hall",   (-32.0, 5.2,-18.0), "#f5f8ff", 10.0),
      ("rear_dock_bay",   ( 24.0, 5.6,-36.8), "#ffecc8", 14.0),
  ]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import oc_game as og


def build():
    oc.reset()

    # Palette matched to Walaby's billboard and reference/canopy.txt (no posters)
    maroon = oc.mat("maroon", "#5c161e", rough=0.45)
    gold = oc.mat("gold", "#e5a428", rough=0.38)
    cream = oc.mat("cream", "#f2eadc", rough=0.55)
    stucco = oc.mat("stucco", "#d6c7ae", rough=0.82)
    charcoal = oc.mat("charcoal", "#2d2b2e", rough=0.55)
    steel = oc.mat("steel", "#68707a", rough=0.48)
    concrete = oc.mat("concrete", "#9a9892", rough=0.90)
    floor_tile = oc.mat("floor_tile", "#cfc7b8", rough=0.72)
    dock_floor = oc.mat("dock_floor", "#8f8d88", rough=0.88)
    glass = oc.mat("glass", "#56798f", rough=0.18)
    oak = oc.mat("oak", "#9e6e42", rough=0.62)
    stainless = oc.mat("stainless", "#b5bcc2", rough=0.32)
    terracotta = oc.mat("terracotta", "#b64b2e", rough=0.60)
    roof_slate = oc.mat("roof_slate", "#464b52", rough=0.68)
    lamp = oc.mat("lamp", "#fff5dc", rough=0.18)

    b = og.Build("walabys_store")

    # Dimensions (game coords: X in [-48, +48], Z in [-38, +38], Y >= 0)
    HW = 48.0   # 96.0 m wide
    FZ = 36.0   # front wall; portico extends to +38.0 (76.0 m total depth)
    RZ = -36.0  # rear wall; loading apron/canopy extends to -38.0
    H_WALL = 7.4
    WT = 0.40   # exterior wall thickness
    IT = 0.25   # interior partition thickness

    # 1. Floor slabs (top flush at Y = 0.04 so lo.y == 0.0 and capsule walks smoothly)
    b.box((0.0, 0.02, 0.0), (96.0, 0.04, 72.0), floor_tile, solid=True)
    # Front sidewalk apron (Z: +36..+38) and rear loading dock apron (Z: -38..-36)
    b.box((0.0, 0.02, 37.0), (96.0, 0.04, 2.0), concrete, solid=True)
    b.box((0.0, 0.02, -37.0), (96.0, 0.04, 2.0), dock_floor, solid=True)
    # Subtle maroon-gold floor runner strips guiding from Entrance (-18) & Exit (+18)
    b.box((-18.0, 0.045, 29.0), (4.6, 0.01, 14.0), maroon, solid=False)
    b.box((18.0, 0.045, 29.0), (4.6, 0.01, 14.0), maroon, solid=False)

    # 2. Exterior walls with generous openings
    # Front wall (Z = +36.0): Entrance at X=-18 (5.6x3.4), Exit at X=+18 (5.6x3.4), storefront windows
    front_gaps = [
        (-36.0, 12.0, 1.1, 4.4),   # west storefront glazing
        (-18.0,  5.6, 0.0, 3.4),   # ENTRANCE door opening
        (  0.0, 16.0, 1.1, 4.4),   # central display glazing
        ( 18.0,  5.6, 0.0, 3.4),   # EXIT door opening
        ( 36.0, 12.0, 1.1, 4.4),   # east dining/taco glazing
    ]
    b.wall("x", FZ, -HW, HW, H_WALL, stucco, gaps=front_gaps, thick=WT, solid=True)
    # Storefront window glazing (non-solid visual glass recessed inside window openings)
    for wx, ww in ((-36.0, 12.0), (0.0, 16.0), (36.0, 12.0)):
        b.box((wx, 2.75, FZ), (ww, 3.3, 0.08), glass, solid=True)
        b.box((wx, 1.10, FZ + 0.06), (ww + 0.3, 0.14, 0.36), maroon, solid=False)
        b.box((wx, 4.40, FZ + 0.06), (ww + 0.3, 0.18, 0.36), maroon, solid=False)

    # Rear wall (Z = -36.0): Two wide loading dock bays at X=+16 and X=+32 (4.4x4.2)
    rear_gaps = [
        (16.0, 4.4, 0.0, 4.2),     # rear loading dock west
        (32.0, 4.4, 0.0, 4.2),     # rear loading dock east
    ]
    b.wall("x", RZ, -HW, HW, H_WALL, stucco, gaps=rear_gaps, thick=WT, solid=True)

    # West wall (X = -48.0): High clerestory windows along retail zone
    west_gaps = [
        (12.0, 14.0, 3.8, 5.8),
        (-4.0, 10.0, 3.8, 5.8),
    ]
    b.wall("z", -HW, RZ, FZ, H_WALL, stucco, gaps=west_gaps, thick=WT, solid=True)
    for wz, ww in ((12.0, 14.0), (-4.0, 10.0)):
        b.box((-HW, 4.8, wz), (0.08, 2.0, ww), glass, solid=True)

    # East wall (X = +48.0): Dining windows + rear staff service door (Z = -26.0, 2.4x2.8)
    east_gaps = [
        ( 12.0, 14.0, 1.1, 4.4),   # east dining window
        ( -2.0, 10.0, 1.1, 4.4),   # taco area window
        (-26.0,  2.4, 0.0, 2.8),   # rear staff service door
    ]
    b.wall("z", HW, RZ, FZ, H_WALL, stucco, gaps=east_gaps, thick=WT, solid=True)
    for wz, ww in ((12.0, 14.0), (-2.0, 10.0)):
        b.box((HW, 2.75, wz), (0.08, 3.3, ww), glass, solid=True)

    # Exterior maroon wainscoting band & perimeter parapet fascia with gold stripe + cream crown
    for sz in (-1, 1):
        # Upper parapet fascia
        b.box((0.0, 7.65, sz * (FZ + 0.08)), (96.4, 1.30, 0.24), maroon, solid=False)
        b.box((0.0, 7.35, sz * (FZ + 0.22)), (96.5, 0.26, 0.05), gold, solid=False)
        b.box((0.0, 8.26, sz * (FZ + 0.22)), (96.5, 0.14, 0.06), cream, solid=False)
    for sx in (-1, 1):
        b.box((sx * (HW + 0.08), 7.65, 0.0), (0.24, 1.30, 72.4), maroon, solid=False)
        b.box((sx * (HW + 0.22), 7.35, 0.0), (0.05, 0.26, 72.5), gold, solid=False)
        b.box((sx * (HW + 0.22), 8.26, 0.0), (0.06, 0.14, 72.5), cream, solid=False)

    # 3. Distinctive Aerial Silhouette: Main Roof, Clerestory Spine, Twin Porticoes, Crest Tower
    # Main flat roof deck (Y = 7.4..7.8)
    b.box((0.0, 7.6, 0.0), (96.0, 0.40, 72.0), roof_slate, solid=True)

    # Raised central clerestory hall (X: -36..+36, Z: -14..+14, Y: 7.8..11.2) + standing-seam gable (peak 14.0)
    b.box((0.0, 9.5, 0.0), (72.0, 3.4, 28.0), maroon, solid=True)
    # Clerestory daylight strips on north (+Z) and south (-Z) faces
    for sz in (-1, 1):
        b.box((0.0, 9.4, sz * 14.05), (66.0, 1.4, 0.08), glass, solid=False)
        b.box((0.0, 10.8, sz * 14.08), (72.2, 0.28, 0.08), gold, solid=False)
    b.gable((0.0, 11.2, 0.0), (72.4, 28.6), 2.8, roof_slate, ridge="x", ends=maroon, solid=True)
    # Gold ridge cap along the 72 m spine (bold aerial marker)
    b.box((0.0, 14.05, 0.0), (72.5, 0.22, 0.55), gold, solid=False)

    # Twin front entrance/exit gable porticoes (X = -18 and X = +18, projecting to Z = +38.0)
    for px in (-18.0, 18.0):
        # Canopy deck & maroon/gold fascia
        b.box((px, 5.2, 37.0), (13.0, 0.90, 2.0), maroon, solid=True)
        b.box((px, 5.0, 38.02), (13.1, 0.24, 0.05), gold, solid=False)
        b.box((px, 5.62, 38.02), (13.1, 0.12, 0.06), cream, solid=False)
        # Gable pediment rising above parapet (Y = 5.65 -> 11.8)
        b.gable((px, 5.65, 36.2), (13.0, 3.6), 4.6, roof_slate, ridge="z", ends=maroon, solid=True)
        # Bold gold chevron trim at portico fascia
        b.box((px, 6.2, 38.04), (8.4, 0.32, 0.06), gold, solid=False)
        # Four sturdy outer columns framing the 5.6 m wide door (clear gap between x = px +/- 4.6)
        for cx in (-5.6, -4.4, 4.4, 5.6):
            if abs(cx) > 5.0:
                b.box((px + cx, 2.4, 37.55), (0.65, 4.8, 0.65), maroon, solid=True)
                b.box((px + cx, 0.45, 37.55), (0.80, 0.90, 0.80), cream, solid=False)
        # Under-canopy warm lamp panel
        b.box((px, 4.72, 37.0), (6.4, 0.06, 0.90), lamp, solid=False)

    # Central architectural landmark lantern tower (X=0, Z=+24, rising to Y=16.6) — pure geometry, no posters
    b.box((0.0, 10.6, 24.0), (12.0, 5.6, 12.0), maroon, solid=True)
    for sx in (-1, 1):
        b.box((sx * 6.05, 11.4, 24.0), (0.08, 2.2, 7.6), gold, solid=False)
        b.box((sx * 6.08, 11.4, 24.0), (0.06, 1.4, 6.4), cream, solid=False)
    for sz in (-1, 1):
        b.box((0.0, 11.4, 24.0 + sz * 6.05), (7.6, 2.2, 0.08), gold, solid=False)
        b.box((0.0, 11.4, 24.0 + sz * 6.08), (6.4, 1.4, 0.06), cream, solid=False)
    # Stepped pyramidal cap (two tiers)
    b.box((0.0, 13.8, 24.0), (12.6, 0.80, 12.6), gold, solid=False)
    b.box((0.0, 14.9, 24.0), (8.2, 1.4, 8.2), roof_slate, solid=True)
    b.box((0.0, 16.0, 24.0), (3.4, 0.90, 3.4), gold, solid=False)

    # Rear loading canopy (X: +8..+40, Z: -38..-36, Y = 4.9) + dock bumpers
    b.box((24.0, 4.9, -37.0), (32.0, 0.45, 2.0), steel, solid=True)
    b.box((24.0, 4.9, -38.02), (32.0, 0.45, 0.05), maroon, solid=False)
    for bx in (13.5, 18.5, 29.5, 34.5):
        b.box((bx, 0.65, -36.30), (0.35, 1.1, 0.25), charcoal, solid=True)

    # Rooftop HVAC mechanical screens on rear flanks (aerial detail)
    for hx in (-30.0, 30.0):
        b.box((hx, 8.8, -24.0), (14.0, 2.0, 9.0), steel, solid=True)

    # 4. Interior Partitions (Restroom Wing & Separate Rear Loading / Back-of-House)
    # Main east-west back-of-house partition at Z = -14.0:
    #   Restroom corridor opening at X = -32.0 (4.4 m wide x 3.2 m high)
    #   Staff service pass-through at X = +4.0 (3.2 m wide x 3.2 m high)
    b.wall("x", -14.0, -HW + 0.2, HW - 0.2, H_WALL, cream, gaps=[
        (-32.0, 4.4, 0.0, 3.2),
        (  4.0, 3.2, 0.0, 3.2),
    ], thick=IT, solid=True)

    # North-south divider separating Restroom Wing (X < -20) from Rear Loading/Storage (X > -20)
    b.wall("z", -20.0, RZ + 0.2, -14.0, H_WALL, cream, gaps=[], thick=IT, solid=True)

    # Restroom Wing interior (X: -48..-20, Z: -36..-14):
    # Accessible hallway Z in [-20, -14], West & East restroom bays south of Z = -20.0
    b.wall("x", -20.0, -47.8, -20.0, 4.2, cream, gaps=[
        (-40.0, 2.6, 0.0, 2.8),   # West restroom open entry
        (-28.0, 2.6, 0.0, 2.8),   # East restroom open entry
    ], thick=IT, solid=True)
    b.wall("z", -34.0, -35.8, -20.0, 4.2, cream, gaps=[], thick=IT, solid=True)
    # Restroom washbasin counters (along Z = -34.8 inside each bay, plenty of turning radius)
    b.box((-41.0, 0.45, -34.8), (8.0, 0.90, 0.80), stainless, solid=True)
    b.box((-27.0, 0.45, -34.8), (8.0, 0.90, 0.80), stainless, solid=True)
    # Restroom signage fascia (geometric maroon/gold header bar over corridor entry)
    b.box((-32.0, 3.65, -13.8), (6.4, 0.60, 0.14), maroon, solid=False)
    b.box((-32.0, 3.40, -13.72), (6.4, 0.10, 0.04), gold, solid=False)

    # 5. Economical Modular Retail Fixtures (wide accessible aisles >= 3.0 m everywhere)
    # Checkout Till Bank (6 modular tills at Z = +25.0, X = -8, -4, 0, +4, +8, +12 -> 2.8 m clear lanes)
    for tx in (-8.0, -4.0, 0.0, 4.0, 8.0, 12.0):
        b.box((tx, 0.48, 25.0), (1.10, 0.96, 3.20), maroon, solid=True)
        b.box((tx, 0.98, 25.0), (1.16, 0.06, 3.26), oak, solid=False)
        # Low-poly register monitor
        b.box((tx, 1.24, 24.4), (0.42, 0.36, 0.28), charcoal, solid=False)
    # Overhead till-bank fascia beam
    b.box((2.0, 4.6, 25.0), (24.0, 0.65, 0.50), maroon, solid=False)
    b.box((2.0, 4.3, 25.27), (24.0, 0.12, 0.04), gold, solid=False)

    # West Merchandise Gondola Aisles (4 rows at X = -40, -34, -28, -22, Z in [-6, +12])
    # Pitch = 6.0 m, shelf width = 1.4 m -> 4.6 m clear accessible aisles!
    for gx in (-40.0, -34.0, -28.0, -22.0):
        b.box((gx, 0.95, 3.0), (1.40, 1.90, 16.0), cream, solid=True)
        b.box((gx, 1.95, 3.0), (1.48, 0.14, 16.1), maroon, solid=False)
        # End-cap display accents
        for ez in (-5.2, 11.2):
            b.box((gx, 0.70, ez), (1.40, 1.40, 0.70), gold, solid=True)

    # Center-West Famous Jerky Counter (island bar at X in [-10, +4], Z in [-4, +10])
    # Walkable all around (4+ m clearance on every side)
    b.box((-3.0, 0.52, 3.0), (12.0, 1.04, 5.2), maroon, solid=True)
    b.box((-3.0, 1.08, 3.0), (12.2, 0.08, 5.4), oak, solid=False)
    b.box((-3.0, 1.46, 3.0), (10.6, 0.68, 3.6), glass, solid=False)  # jerky display case
    # Suspended gold-trimmed canopy over Jerky Counter
    b.box((-3.0, 4.4, 3.0), (13.0, 0.70, 6.0), maroon, solid=False)
    b.box((-3.0, 4.08, 3.0), (13.1, 0.14, 6.1), gold, solid=False)
    for sx in (-5.8, 5.8):
        for sz in (-2.4, 2.4):
            b.box((-3.0 + sx, 2.75, 3.0 + sz), (0.18, 3.3, 0.18), charcoal, solid=False)

    # Center-East Kangaroo Taco Counter (X in [+14, +34], Z in [-6, +8])
    # L-shaped hot-food service counter + stainless exhaust hood + condiment island
    b.box((24.0, 0.52, 4.0), (16.0, 1.04, 1.4), terracotta, solid=True)
    b.box((24.0, 1.08, 4.0), (16.2, 0.08, 1.5), oak, solid=False)
    # Rear prep line & stainless hood (leaving 2.6 m staff alley inside the counter)
    b.box((24.0, 0.48, -2.0), (15.0, 0.96, 1.2), stainless, solid=True)
    b.box((24.0, 3.80, -2.0), (15.4, 0.90, 1.8), stainless, solid=False)
    # Taco counter overhead maroon/gold menu soffit
    b.box((24.0, 4.40, 4.0), (16.8, 0.75, 1.8), maroon, solid=False)
    b.box((24.0, 4.05, 4.92), (16.9, 0.16, 0.04), gold, solid=False)
    # Condiment & salsa island in front of taco counter (Z = +10.5, leaving 5.0 m queue clearance)
    b.box((24.0, 0.50, 10.5), (6.0, 1.00, 1.2), oak, solid=True)

    # East Window Dining Tables (4 low-poly roadside tables along X = +42.5, clear of 4 m walkway)
    for dz in (14.0, 7.0, 0.0, -7.0):
        b.box((42.5, 0.76, dz), (2.4, 0.08, 1.4), oak, solid=True)
        b.box((42.5, 0.38, dz), (0.30, 0.76, 0.30), charcoal, solid=True)
        for sz in (-1.05, 1.05):
            b.box((42.5, 0.44, dz + sz), (2.2, 0.12, 0.55), maroon, solid=True)

    # Rear Back-of-House Pallet Racks (X: -14..+6, Z = -26.0, well clear of dock bays at X=+16, +32)
    for rx in (-12.0, -4.0):
        b.box((rx, 1.80, -26.0), (2.0, 3.60, 10.0), steel, solid=True)
    # Interior ceiling light strips (visual)
    for lx in (-30.0, -3.0, 24.0):
        for lz in (24.0, 4.0):
            b.box((lx, 7.32, lz), (8.0, 0.08, 0.80), lamp, solid=False)

    # 6. Markers (in Blender coords via og.bl)
    marker_defs = [
        ("entrance_door",     (-18.0, 0.04,  36.0),   0.0),
        ("exit_door",         ( 18.0, 0.04,  36.0), 180.0),
        ("tills_bank",        (  2.0, 0.04,  28.0), 180.0),
        ("jerky_counter",     ( -3.0, 0.04,   8.0), 180.0),
        ("taco_counter",      ( 24.0, 0.04,   7.0), 180.0),
        ("restroom_entry",    (-32.0, 0.04, -14.0), 180.0),
        ("service_pass_door", (  4.0, 0.04, -14.0), 180.0),
        ("rear_dock_west",    ( 16.0, 0.04, -36.0), 180.0),
        ("rear_dock_east",    ( 32.0, 0.04, -36.0), 180.0),
        ("staff_east_door",   ( 48.0, 0.04, -26.0), -90.0),
    ]
    for mname, pos, turn in marker_defs:
        oc.marker(mname, og.bl(pos), turn=turn)

    record = b.done(
        notes=(
            "Walaby's Road Stop flagship walk-in store (96 x 76 m, +Y up, +Z front). "
            "Gold-on-maroon roadside architecture with clerestory gable spine, twin front porticoes, "
            "and central landmark lantern. Accessible entrance/exit, 6 tills, jerky bar, kangaroo taco "
            "counter, restroom wing, and separate rear loading docks. No posters, cars, or people."
        ),
        shots=(("front", 32, 22), ("back", 212, 24)),
        middle=(0.0, 0.0, 5.5),
    )
    return record


build()
