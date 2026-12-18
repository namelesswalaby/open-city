"""Oxgate Municipal Transfer & Brush Yard (`oxgate_dump`, PACK.md 17 December, night).

Chosen (site layout & gate):
  * Footprint 110.0 x 70.0 m (X: -55..+55 m, Z: -35..+35 m), origin on ground at middle,
    +Z is the gate on Bottom Road.
  * Gate lane is placed on the south-east frontage (x = +40.0 m, z = +13..+35 m) so a vehicle
    entering northward (-Z) from Bottom Road pulls onto the flush 3.6 x 12.0 m platform truck
    scale with its driver's window directly beside the green corrugated-tin gate shack's east
    sliding receipt window (x = +37.4 m). Past the scale, two angled concrete Jersey barriers
    narrow the throat to 4.8 m before opening into a wide central circulation apron.
  * The iron pipe gate (`gate` + child `gate-colonly`, pivoted at east hinge post
    (43.60, 0.85, 32.50)) is built swung open 88 deg inward along the clear east lane edge so
    the yard is immediately drivable on a Saturday (with full clearance from the shack, step,
    and scale) while the game can rotate `gate` +88 deg around Y to close it across the 7.2 m
    opening.
  * Tipping platform (34.0 x 12.0 m concrete deck at exact y = 1.50 m, south-west quadrant) is
    climbed from the east via a 17.0 m earth ramp (1:11.33 slope, gentler than 1:10) with a
    7.4 m drivable top and sloped earth flanks. Both ramp and deck are smooth `solid-colonly`
    surfaces (walkable and drivable; west end keeps a low 0.14 m wheel stop so fast vehicles
    can launch cleanly). Four hollow open-top roll-off bins (6.5 x 2.4 x 1.8 m) stand below the
    north tipping kerb: scrap iron, asphalt shingles, flattened cardboard, and bulky waste.
  * Three covered concrete transfer hoppers (north-west quadrant) sit side-by-side under one
    sloped steel roof (6.8 m front clearance down to 5.4 m rear), mouths at 2.0 m truck tipping
    height with sloped concrete funnel pits and steel bumper rails.
  * Brush pit (north-east quadrant) is a wide shallow hollow wrapped on three sides by a 2.55 m
    high U-shaped earth berm (`solid-colonly`), opening south-west directly onto the compacted
    gravel loader push-pad. Beside the brush pit stands the yellow steel emergency sand hopper
    on four braced steel legs (1.95 m clear under discharge chute for a loader bucket or barrow)
    with a dry sand spill cone beneath it.

Run with:  python3 art/build.py oxgate_dump
Writes mods/base/models/oxgate_dump.glb and art/data/oxgate_dump.json.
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
    # Ground & paving
    "yard_dirt": "#7b6c58",
    "gravel_lane": "#928d82",
    "gravel_pad": "#a09b90",
    "gravel_rut": "#7a756b",
    "concrete": "#b2afa7",
    "concrete_dark": "#8d8a82",
    "concrete_kerb": "#d2a82e",
    # Earth berm & brush pit
    "earth_berm": "#6f5d47",
    "berm_grass": "#5a6b42",
    "mulch_dark": "#47392b",
    "bark_dark": "#4f3e2d",
    "bark_grey": "#6c6358",
    "wood_split": "#baa078",
    "brush_dry": "#5c593c",
    # Gate shack & scale
    "tin_green": "#486852",
    "tin_green_dk": "#36503e",
    "roof_galv": "#9aa1a6",
    "roof_rust": "#7d6858",
    "shack_trim": "#d6d2c6",
    "glass_dark": "#2c3d46",
    "shack_floor": "#82807a",
    "wood_counter": "#7d5e3e",
    "scale_steel": "#50565c",
    "safety_yellow": "#dfb128",
    "safety_red": "#be332a",
    "sign_panel": "#f0ece0",
    # Roll-off bins & waste
    "bin_blue": "#3f5b70",
    "bin_olive": "#58614c",
    "bin_green": "#3d6250",
    "bin_rust": "#784c3a",
    "scrap_iron": "#5b5552",
    "scrap_rust": "#8a4a31",
    "shingle_char": "#3b3c40",
    "shingle_brn": "#5a4d44",
    "cardboard": "#a8875b",
    "cardboard_dk": "#876b46",
    "mattress": "#cdc6b6",
    "bulky_wood": "#6e4e34",
    # Transfer hoppers & sand hopper
    "steel_beam": "#41484f",
    "pit_dark": "#2b2c2e",
    "hopper_yel": "#cfa024",
    "sand_dry": "#d6c192",
    "thermos_red": "#b52d26",
}


def build():
    oc.reset()
    shiny = ("roof_galv", "scale_steel", "glass_dark", "safety_yellow")
    m = {k: oc.mat(k, v, rough=0.40 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_dump")
    b.first = m["concrete"]

    # =========================================================================
    # 1. YARD GROUND APRONS (110 x 70 m: X -55..+55, Z -35..+35, visual only)
    # =========================================================================
    # Base compacted dirt/gravel yard footprint (exact 108 x 68 m inside 110 x 70 m envelope)
    b.box((0.0, 0.018, 0.0), (108.0, 0.036, 68.0), m["yard_dirt"])
    # Non-overlapping gravel drive lanes (zero coplanar flicker)
    # 1) South entry lane from Bottom Road (+Z) to central yard (z = +13.0..+34.0)
    b.box((40.0, 0.026, 23.5), (11.0, 0.052, 21.0), m["gravel_lane"])
    # 2) Wide central east-west circulation apron (z = -9.0..+13.0, x = -46.0..+50.0)
    b.box((2.0, 0.026, 2.0), (96.0, 0.052, 22.0), m["gravel_lane"])
    # 3) Approach pad to the tipping ramp (z = +13.0..+27.0, x = +3.0..+29.0, clear of entry lane)
    b.box((16.0, 0.026, 20.0), (26.0, 0.052, 14.0), m["gravel_lane"])
    # 4) Gravel push-pad where Darryl's tracked loader works (z = -25.0..-9.0, x = +1.0..+23.0)
    b.box((12.0, 0.028, -17.0), (22.0, 0.056, 16.0), m["gravel_pad"])
    # Loader track rut bands on the push-pad
    for rz in (-20.0, -18.7, -14.2, -12.9):
        b.box((13.0, 0.058, rz), (14.0, 0.030, 0.55), m["gravel_rut"])
    # 5) Concrete truck apron in front of transfer hoppers (z = -21.0..-9.0, x = -47.0..-11.0)
    b.box((-29.0, 0.028, -15.0), (36.0, 0.056, 12.0), m["concrete"])
    # 6) Concrete pad beneath the 4 roll-off bins (z = +11.8..+15.2, raised 4 mm above central lane)
    b.box((-29.0, 0.030, 13.5), (36.0, 0.060, 3.4), m["concrete_dark"])
    # Front roadside fence wings along Bottom Road (+Z, z = +33.0) framing the gate opening
    for fx0, fx1 in ((-52.0, 35.8), (44.2, 52.0)):
        span = fx1 - fx0
        mid = (fx0 + fx1) / 2.0
        for ry in (0.55, 1.10):
            b.box((mid, ry, 33.0), (span, 0.05, 0.05), m["steel_beam"])
        n_posts = max(2, int(span / 8.0) + 1)
        for i in range(n_posts):
            px = fx0 + span * i / (n_posts - 1)
            b.box((px, 0.68, 33.0), (0.10, 1.36, 0.10), m["steel_beam"])

    # =========================================================================
    # 2. GATE LANE (+Z BOTTOM ROAD ENTRY, x = +40.0 m)
    # =========================================================================
    GX = 40.0

    # --- 2a. Iron pipe swing gate at z = +32.5 m (7.2 m opening: x = 36.4..43.6 m) ---
    # Two heavy yellow steel pipe gateposts on concrete collars (solid=True)
    for px in (36.25, 43.75):
        b.box((px, 0.14, 32.50), (0.44, 0.28, 0.44), m["concrete"], solid=True)
        b.box((px, 0.88, 32.50), (0.20, 1.48, 0.20), m["safety_yellow"], solid=True)
        b.box((px, 1.64, 32.50), (0.24, 0.05, 0.24), m["steel_beam"])
    # Hinge collars on east post (keeps open gate leaf along empty east lane edge, 100% clear of shack)
    for hy in (0.48, 1.24):
        b.box((43.62, hy, 32.50), (0.12, 0.08, 0.10), m["steel_beam"])

    # Separate named part `gate` pivoted at east hinge post (43.60, 0.85, 32.50),
    # built swung OPEN 88 deg inward (northward along clear east lane edge) so vehicles drive
    # right in on Saturday while the game can rotate `gate` +88 deg around Y to shut it.
    gate_pivot = bl((43.60, 0.85, 32.50))
    gate = oc.Part("gate", origin=gate_pivot, parent=b.seen)
    gate_col = oc.Part("gate-colonly", origin=gate_pivot, parent=gate)

    def g_pt(dist_along, y):
        """Point along the open gate leaf (angled 88 deg inward toward -Z from -X)."""
        ang = math.radians(88.0)
        return (43.60 - math.cos(ang) * dist_along, y, 32.50 - math.sin(ang) * dist_along)

    # Top and bottom heavy iron pipe rails (7.0 m long, 0.075 m square section) + mid rail
    for ry, mat_r in ((0.48, m["safety_yellow"]), (0.86, m["safety_red"]), (1.24, m["safety_yellow"])):
        gate.beam(bl(g_pt(0.0, ry)), bl(g_pt(7.00, ry)), 0.07, 0.07, mat_r)
    # Vertical stiles & braces
    for d in (0.08, 2.35, 4.70, 6.95):
        gate.beam(bl(g_pt(d, 0.46)), bl(g_pt(d, 1.28)), 0.065, 0.065, m["steel_beam"])
    # Diagonal stiffening pipe
    gate.beam(bl(g_pt(0.10, 0.50)), bl(g_pt(4.65, 1.22)), 0.055, 0.055, m["safety_yellow"])
    # Child collider following the open gate leaf
    gate_col.beam(bl(g_pt(0.0, 0.86)), bl(g_pt(7.00, 0.86)), 0.16, 0.90, b.first)

    # --- 2b. Flush platform truck scale in gate lane (x = 40.0, z = 18.0..30.0 m) ---
    # Concrete pit curb framing the scale deck (y = 0.00..0.06 m)
    b.box((GX, 0.03, 24.0), (4.10, 0.06, 13.80), m["concrete_dark"], solid=True)
    # Steel weigh deck flush at y = 0.065 m (drivable solid)
    b.box((GX, 0.045, 24.0), (3.56, 0.05, 11.60), m["scale_steel"], solid=True)
    # Beveled concrete entry (+Z) and exit (-Z) approach ramps (1.2 m long, smooth transition)
    for sz_edge, sz_tip in ((30.90, 32.10), (17.10, 15.90)):
        z_lo, z_hi = min(sz_edge, sz_tip), max(sz_edge, sz_tip)
        top_lo = 0.06 if abs(z_lo - sz_edge) < 1e-4 else 0.015
        top_hi = 0.06 if abs(z_hi - sz_edge) < 1e-4 else 0.015
        outline = [(GX - 2.05, z_hi), (GX + 2.05, z_hi), (GX + 2.05, z_lo), (GX - 2.05, z_lo)]
        b.slab(outline, 0.0, 0.06, m["concrete"], solid=True, top_y=[top_hi, top_hi, top_lo, top_lo])
    # Low yellow steel wheel-guide curbs along both sides of the weigh deck (3.56 m clear between)
    for side in (-1, 1):
        b.box((GX + side * 1.92, 0.12, 24.0), (0.14, 0.14, 11.60), m["safety_yellow"], solid=True)

    # --- 2c. Green corrugated-tin gate shack (3.2 x 4.2 m, west of scale: driver side!) ---
    SX = 35.80      # spans x = 34.20 .. 37.40 (east wall is 0.68 m from scale curb!)
    SZ = 24.00      # spans z = 21.90 .. 26.10
    SW, SD = 3.20, 4.20
    SH_FLOOR = 0.18
    SH_W_TOP = 3.06  # west eave (generous headroom above south sign_panel)
    SH_E_TOP = 2.76  # east eave (gentle shed roof sloping toward lane with overhang)

    # Concrete foundation slab (y = 0.00..0.18 m, walkable solid)
    b.box((SX, SH_FLOOR / 2.0, SZ), (SW + 0.12, SH_FLOOR, SD + 0.12), m["shack_floor"], solid=True)
    # Concrete entry step outside the south (+Z) door (z = 26.10..26.82 m, y = 0.00..0.14 m)
    b.box((SX, 0.07, SZ + SD / 2.0 + 0.36), (1.42, 0.14, 0.72), m["concrete"], solid=True)

    # Walkable walls (`solid=True` with door & sliding receipt window cut cleanly)
    # South wall (+Z, z = 26.02): open walkable door (1.02 m wide x 2.12 m tall, y = 0.18..2.30)
    b.wall("x", SZ + SD / 2.0 - 0.08, SX - SW / 2.0, SX + SW / 2.0, SH_E_TOP, m["tin_green"],
           gaps=[(SX, 1.02, SH_FLOOR, SH_FLOOR + 2.12)], thick=0.16, bottom=SH_FLOOR, solid=True)
    # Triangular gable filler strips on south & north walls sealing flush up to sloped shed roof
    for gz0, gz1 in ((SZ + SD / 2.0 - 0.16, SZ + SD / 2.0), (SZ - SD / 2.0, SZ - SD / 2.0 + 0.16)):
        g_outline = [(SX - SW / 2.0, gz1), (SX + SW / 2.0, gz1),
                     (SX + SW / 2.0, gz0), (SX - SW / 2.0, gz0)]
        b.slab(g_outline, SH_E_TOP - 0.02, SH_W_TOP, m["tin_green"], solid=True,
               bottom_y=[SH_E_TOP - 0.02, SH_E_TOP - 0.02, SH_E_TOP - 0.02, SH_E_TOP - 0.02],
               top_y=[SH_W_TOP, SH_E_TOP, SH_E_TOP, SH_W_TOP])
    # Swung-open wooden/steel door leaf outside-west of opening (clear of 1.02 m doorway)
    b.box((SX - 0.56, SH_FLOOR + 1.05, SZ + SD / 2.0 + 0.48), (0.06, 2.08, 0.94), m["shack_trim"])
    # Door frame jambs & lintel
    for dx in (-0.54, 0.54):
        b.box((SX + dx, SH_FLOOR + 1.06, SZ + SD / 2.0), (0.06, 2.12, 0.18), m["shack_trim"])
    b.box((SX, SH_FLOOR + 2.15, SZ + SD / 2.0), (1.16, 0.07, 0.18), m["shack_trim"])

    # North wall (-Z, z = 21.98): small yard-watch window (1.10 x 0.85 m)
    b.wall("x", SZ - SD / 2.0 + 0.08, SX - SW / 2.0, SX + SW / 2.0, SH_E_TOP, m["tin_green"],
           gaps=[(SX, 1.10, 1.15, 2.00)], thick=0.16, bottom=SH_FLOOR, solid=True)
    b.box((SX, 1.575, SZ - SD / 2.0 + 0.08), (1.06, 0.81, 0.06), m["glass_dark"], solid=True)
    # West wall (-X, x = 34.28): solid corrugated tin
    b.wall("z", SX - SW / 2.0 + 0.08, SZ - SD / 2.0, SZ + SD / 2.0, SH_W_TOP, m["tin_green"],
           thick=0.16, bottom=SH_FLOOR, solid=True)
    # East wall (+X, x = 37.32, facing truck scale): sliding receipt window (1.50 m wide x 0.92 m tall)
    b.wall("z", SX + SW / 2.0 - 0.08, SZ - SD / 2.0, SZ + SD / 2.0, SH_E_TOP, m["tin_green"],
           gaps=[(SZ, 1.50, 1.06, 1.98)], thick=0.16, bottom=SH_FLOOR, solid=True)
    # Sliding receipt window: left pane closed (dark glass), right half slid open + exterior receipt sill
    b.box((SX + SW / 2.0 - 0.08, 1.52, SZ - 0.36), (0.05, 0.86, 0.72), m["glass_dark"])
    b.box((SX + SW / 2.0 - 0.03, 1.52, SZ - 0.02), (0.04, 0.88, 0.05), m["shack_trim"])
    b.box((SX + SW / 2.0 + 0.08, 1.04, SZ), (0.28, 0.06, 1.62), m["scale_steel"])  # exterior receipt ledge
    b.box((SX + SW / 2.0 + 0.02, 2.00, SZ), (0.14, 0.06, 1.60), m["shack_trim"])   # window head trim
    # Corrugation vertical tin ribs on exterior walls (4 cm proud, rhythmic industrial read)
    for rz in (-1.7, -1.1, -0.5, 0.1, 0.7, 1.3, 1.8):
        b.box((SX - SW / 2.0 - 0.02, 1.55, SZ + rz), (0.04, 2.68, 0.06), m["tin_green_dk"])
    for rx in (-1.2, -0.6, 0.0, 0.6, 1.2):
        b.box((SX + rx, 1.55, SZ - SD / 2.0 - 0.02), (0.06, 2.48, 0.04), m["tin_green_dk"])
    # Sloped corrugated galvanized shed roof with overhang over the receipt window & front door
    roof_pts = [
        (SX - SW / 2.0 - 0.25, SZ + SD / 2.0 + 0.45),
        (SX + SW / 2.0 + 0.55, SZ + SD / 2.0 + 0.45),
        (SX + SW / 2.0 + 0.55, SZ - SD / 2.0 - 0.25),
        (SX - SW / 2.0 - 0.25, SZ - SD / 2.0 - 0.25),
    ]
    b.slab(roof_pts, SH_E_TOP, SH_W_TOP + 0.12, m["roof_galv"], solid=True,
           bottom_y=[SH_W_TOP - 0.02, SH_E_TOP - 0.06, SH_E_TOP - 0.06, SH_W_TOP - 0.02],
           top_y=[SH_W_TOP + 0.10, SH_E_TOP + 0.06, SH_E_TOP + 0.06, SH_W_TOP + 0.10])
    # Blank municipal sign_panel mounted on the south (+Z) eave fascia facing Bottom Road
    # Top at y = 2.71 sits strictly below the 2.76..3.06 m sloped shed roof soffit (zero poke-through)
    b.box((SX, 2.53, SZ + SD / 2.0 + 0.05), (2.16, 0.36, 0.06), m["steel_beam"])
    b.box((SX, 2.53, SZ + SD / 2.0 + 0.09), (2.02, 0.28, 0.04), m["sign_panel"])
    # Interior receipt counter, scale readout monitor, and Albert's red coffee thermos
    b.box((SX + SW / 2.0 - 0.46, 1.00, SZ), (0.60, 0.06, 2.30), m["wood_counter"])
    for cz in (SZ - 0.95, SZ + 0.95):
        b.box((SX + SW / 2.0 - 0.46, 0.58, cz), (0.52, 0.80, 0.06), m["wood_counter"])
    b.box((SX + SW / 2.0 - 0.42, 1.18, SZ - 0.55), (0.28, 0.30, 0.34), m["steel_beam"])
    b.seen.disc(bl((SX + SW / 2.0 - 0.40, 1.16, SZ + 0.52)), 0.055, 0.26, m["thermos_red"], axis="z", sides=6)
    # Protective yellow steel pipe bollards guarding the shack's two lane-side corners
    for bz in (SZ - SD / 2.0 - 0.22, SZ + SD / 2.0 + 0.22):
        b.box((SX + SW / 2.0 + 0.28, 0.52, bz), (0.16, 1.04, 0.16), m["safety_yellow"], solid=True)

    # --- 2d. Two concrete highway (Jersey) barriers narrowing the lane past the shack ---
    # Profile: base 0.62 m wide, foot 0.16 m tall, sloped middle to 0.24 m at y = 0.44, top 0.18 m at y = 0.86
    jersey_sec = [(-0.31, 0.0), (0.31, 0.0), (0.31, 0.16), (0.14, 0.44), (0.09, 0.86),
                  (-0.09, 0.86), (-0.14, 0.44), (-0.31, 0.16)]
    # Angled slightly inward past the scale exit (z = 16.8 -> 13.4), leaving exact 4.6 m clear throat
    b.extrude([(36.90, 16.60), (37.55, 13.40)], jersey_sec, m["concrete"], solid=True)
    b.extrude([(43.10, 16.60), (42.45, 13.40)], jersey_sec, m["concrete"], solid=True)
    # Yellow hazard marker caps aligned cleanly along both angled Jersey barriers
    b.beam((37.13, 0.89, 15.45), (37.31, 0.89, 14.55), 0.14, 0.06, m["safety_yellow"])
    b.beam((42.87, 0.89, 15.45), (42.69, 0.89, 14.55), 0.14, 0.06, m["safety_yellow"])

    # =========================================================================
    # 3. TIPPING PLATFORM (1.50 m UP), 1:11.3 EARTH RAMP & 4 OPEN ROLL-OFF BINS
    # =========================================================================
    DECK_Y = 1.50
    DX0, DX1 = -46.0, -12.0   # 34.0 m long along X
    DZ0, DZ1 = 15.0, 27.0     # 12.0 m deep along Z (north drop edge at z = 15.0)

    # Solid concrete tipping platform deck (y = 0.00..1.50 m, smooth walkable & drivable top)
    b.box(((DX0 + DX1) / 2.0, DECK_Y / 2.0, (DZ0 + DZ1) / 2.0),
          (DX1 - DX0, DECK_Y, DZ1 - DZ0), m["concrete"], solid=True)
    # North retaining wall buttress piers along z = 15.0 between bin bays
    for px in (-45.6, -37.25, -29.25, -21.25, -12.4):
        b.box((px, DECK_Y / 2.0, DZ0 - 0.18), (0.45, DECK_Y, 0.36), m["concrete_dark"])
    # Wheel-stop safety-yellow concrete kerb along north tipping edge (z = 15.16, 0.22 m tall)
    b.box(((DX0 + DX1) / 2.0, DECK_Y + 0.11, DZ0 + 0.16), (DX1 - DX0, 0.22, 0.32),
          m["concrete_kerb"], solid=True)
    # Rear (south) safety kerb along z = 26.84 (0.24 m tall)
    b.box(((DX0 + DX1) / 2.0, DECK_Y + 0.12, DZ1 - 0.16), (DX1 - DX0, 0.24, 0.32),
          m["concrete_dark"], solid=True)
    # Low 0.12 m yellow caution strip at west end (x = -45.85) — low enough to launch off cleanly!
    b.box((DX0 + 0.15, DECK_Y + 0.04, (DZ0 + DZ1) / 2.0), (0.30, 0.08, DZ1 - DZ0 - 0.64),
          m["concrete_kerb"])

    # --- 3a. Earth Ramp climbing westward onto tipping deck (17.0 m run for 1.50 m rise = 1:11.33!) ---
    RAMP_X0 = -12.0   # flush with deck east face at y = 1.50 m
    RAMP_X1 = 5.0     # toe on yard grade at y = 0.00 m
    RZ0, RZ1 = 17.4, 24.8  # 7.4 m wide smooth drivable gravel-topped roadbed
    # Drivable ramp core wedge (`solid=True`, smooth flush transition y = 0.00 -> 1.50 m)
    ramp_outline = [(RAMP_X0, RZ1), (RAMP_X1, RZ1), (RAMP_X1, RZ0), (RAMP_X0, RZ0)]
    b.slab(ramp_outline, 0.0, DECK_Y, m["gravel_pad"], solid=True,
           top_y=[DECK_Y, 0.02, 0.02, DECK_Y])
    # Sloped earth/grass side embankments flanking the ramp (2.4 m wide down to grade, solid=True)
    # North flank (z = 15.0..17.4)
    flank_n = [(RAMP_X0, RZ0), (RAMP_X1, RZ0), (RAMP_X1, DZ0), (RAMP_X0, DZ0)]
    b.slab(flank_n, 0.0, DECK_Y, m["earth_berm"], solid=True,
           top_y=[DECK_Y - 0.04, 0.02, 0.02, 0.02])
    # South flank (z = 24.8..27.0)
    flank_s = [(RAMP_X0, DZ1), (RAMP_X1, DZ1), (RAMP_X1, RZ1), (RAMP_X0, RZ1)]
    b.slab(flank_s, 0.0, DECK_Y, m["earth_berm"], solid=True,
           top_y=[0.02, 0.02, 0.02, DECK_Y - 0.04])
    # Subtle side earth transition wing behind the deck's south face (z = 27.0..29.6)
    south_slope = [(DX0, 29.6), (DX1, 29.6), (DX1, DZ1), (DX0, DZ1)]
    b.slab(south_slope, 0.0, DECK_Y, m["berm_grass"], solid=True,
           top_y=[0.02, 0.02, DECK_Y - 0.05, DECK_Y - 0.05])

    # --- 3b. Four Open Roll-Off Bins (6.50 x 2.40 x 1.80 m) below the north drop edge ---
    # Each bin is hollow (4 wall colliders + floor collider) so trash/players can enter it.
    BIN_W, BIN_D, BIN_H = 6.50, 2.40, 1.80
    BIN_Z = 13.45   # spans z = 12.25 .. 14.65 (0.35 m clear of deck retaining wall at z = 15.0)
    bin_specs = [
        (-41.25, m["bin_blue"], "scrap"),
        (-33.25, m["bin_olive"], "shingles"),
        (-25.25, m["bin_green"], "cardboard"),
        (-17.25, m["bin_rust"], "bulky"),
    ]
    for bx, bmat, kind in bin_specs:
        # Twin longitudinal steel skid rails on concrete apron (y = 0.00..0.16 m)
        for sz in (-0.76, 0.76):
            b.box((bx, 0.08, BIN_Z + sz), (BIN_W - 0.20, 0.16, 0.14), m["steel_beam"])
        # Bin steel floor (y = 0.16..0.26 m, solid=True)
        b.box((bx, 0.21, BIN_Z), (BIN_W, 0.10, BIN_D), bmat, solid=True)
        # Four hollow side walls (0.10 m thick, y = 0.26..1.80 m, solid=True)
        wall_h = BIN_H - 0.26
        wall_cy = 0.26 + wall_h / 2.0
        b.box((bx, wall_cy, BIN_Z - BIN_D / 2.0 + 0.05), (BIN_W, wall_h, 0.10), bmat, solid=True)
        b.box((bx, wall_cy, BIN_Z + BIN_D / 2.0 - 0.05), (BIN_W, wall_h, 0.10), bmat, solid=True)
        b.box((bx - BIN_W / 2.0 + 0.05, wall_cy, BIN_Z), (0.10, wall_h, BIN_D - 0.20), bmat, solid=True)
        b.box((bx + BIN_W / 2.0 - 0.05, wall_cy, BIN_Z), (0.10, wall_h, BIN_D - 0.20), bmat, solid=True)
        # Top perimeter steel tube rim (thickens silhouette cleanly)
        b.box((bx, BIN_H - 0.04, BIN_Z - BIN_D / 2.0), (BIN_W + 0.08, 0.09, 0.12), m["steel_beam"])
        b.box((bx, BIN_H - 0.04, BIN_Z + BIN_D / 2.0), (BIN_W + 0.08, 0.09, 0.12), m["steel_beam"])
        # External vertical stiffening ribs on front (-Z) wall (visible from central yard)
        for rx in (-2.5, -1.25, 0.0, 1.25, 2.5):
            b.box((bx + rx, wall_cy, BIN_Z - BIN_D / 2.0 - 0.04), (0.08, wall_h - 0.08, 0.08), bmat)
        # Front hook-lift bale & roller wheels at west end
        b.box((bx - BIN_W / 2.0 - 0.08, 0.55, BIN_Z), (0.12, 0.36, 0.26), m["steel_beam"])

        # Small blank sorting-bay sign plaque on steel post at deck kerb facing +Z (toward pickups)
        b.box((bx - 2.65, DECK_Y + 0.62, DZ0 + 0.16), (0.06, 1.24, 0.06), m["steel_beam"])
        b.box((bx - 2.65, DECK_Y + 1.15, DZ0 + 0.215), (0.68, 0.38, 0.05), m["sign_panel"])

        # Distinct sculptural waste loads inside each bin (resting cleanly on floor y = 0.26)
        if kind == "scrap":
            # Mound of rusted iron + protruding I-beams, steel pipes, and sheet metal
            b.seen.prism((bx, -BIN_Z, 0.26, 5.8, 1.9), (bx - 0.3, -BIN_Z, 1.38, 3.6, 1.1), m["scrap_iron"])
            b.beam((bx - 2.4, 0.85, BIN_Z - 0.35), (bx + 1.8, 1.72, BIN_Z + 0.45), 0.18, 0.14, m["scrap_rust"])
            b.beam((bx - 0.9, 1.05, BIN_Z + 0.55), (bx + 2.5, 1.65, BIN_Z - 0.40), 0.12, 0.12, m["roof_galv"])
            b.beam((bx - 2.1, 1.25, BIN_Z + 0.20), (bx - 0.2, 1.88, BIN_Z - 0.30), 0.10, 0.10, m["scrap_rust"])
            b.box((bx + 1.3, 1.35, BIN_Z + 0.25), (1.10, 0.06, 0.85), m["roof_rust"])
        elif kind == "shingles":
            # Heavy dark charcoal & weathered-brown torn asphalt shingle heaps
            b.seen.prism((bx - 0.8, -BIN_Z, 0.26, 4.4, 2.0), (bx - 1.1, -BIN_Z + 0.1, 1.48, 2.1, 1.0), m["shingle_char"])
            b.seen.prism((bx + 1.1, -BIN_Z, 0.26, 3.8, 1.9), (bx + 1.3, -BIN_Z - 0.1, 1.36, 1.8, 0.9), m["shingle_brn"])
            for sx, sy, sz in ((-1.8, 1.44, -0.2), (-0.4, 1.52, 0.3), (0.9, 1.40, -0.25), (1.9, 1.32, 0.2)):
                b.box((bx + sx, sy, BIN_Z + sz), (0.95, 0.12, 0.42), m["shingle_char"])
        elif kind == "cardboard":
            # Stacked flattened cartons & angled open shipping boxes rising past the rim
            b.seen.prism((bx, -BIN_Z, 0.26, 5.9, 2.0), (bx, -BIN_Z, 1.25, 5.2, 1.7), m["cardboard_dk"])
            for cx, cy, cz, cw, ch, cd, cmat in (
                (-1.9, 1.48, -0.25, 1.35, 0.42, 0.95, m["cardboard"]),
                (-0.3, 1.56, 0.20, 1.50, 0.56, 1.10, m["cardboard_dk"]),
                (1.4, 1.44, -0.15, 1.65, 0.36, 1.25, m["cardboard"]),
                (0.5, 1.76, -0.35, 0.95, 0.44, 0.72, m["cardboard"]),
            ):
                b.box((bx + cx, cy, BIN_Z + cz), (cw, ch, cd), cmat)
        else:
            # Bulky waste: sagging mattress, broken dresser carcass, and green porch-glider frame
            b.seen.prism((bx, -BIN_Z, 0.26, 5.9, 2.0), (bx, -BIN_Z, 1.05, 4.8, 1.6), m["bulky_wood"])
            # Old mattress tilted against east end
            b.beam((bx + 0.6, 1.05, BIN_Z), (bx + 2.6, 1.92, BIN_Z), 1.45, 0.24, m["mattress"])
            # Broken wooden dresser carcass
            b.box((bx - 1.8, 1.38, BIN_Z + 0.15), (1.30, 0.95, 0.72), m["bulky_wood"])
            # Twisted metal porch-glider frame sticking above rim
            b.beam((bx - 0.6, 1.15, BIN_Z - 0.35), (bx + 0.9, 1.95, BIN_Z + 0.40), 0.10, 0.08, m["tin_green"])
            b.beam((bx - 0.5, 1.25, BIN_Z + 0.35), (bx + 0.8, 2.02, BIN_Z - 0.30), 0.10, 0.08, m["tin_green"])

    # =========================================================================
    # 4. THREE COVERED CONCRETE TRANSFER HOPPERS (North-West Quadrant)
    # =========================================================================
    HX0, HX1 = -46.0, -12.0     # 34.0 m span across 3 bays
    HZ_BACK = -28.0             # concrete rear wall
    HZ_FRONT = -21.0            # truck tipping edge (concrete bumper curb)
    H_MOUTH = 2.05              # hopper mouth height (matches refuse truck tailgate)
    ROOF_Z0, ROOF_Z1 = -29.2, -15.4  # 13.8 m deep sloped steel roof sheltering trucks while tipping
    ROOF_Y_BACK = 5.40
    ROOF_Y_FRONT = 6.80         # plenty of clearance for raised refuse truck bodies

    # Concrete rear retaining wall along z = -28.0 (y = 0.00..3.60 m, solid=True)
    b.box(((HX0 + HX1) / 2.0, 1.80, HZ_BACK), (HX1 - HX0, 3.60, 0.46), m["concrete_dark"], solid=True)

    # Four concrete divider walls forming three 10.6 m wide covered bays (x = -45.75, -34.58, -23.42, -12.25)
    div_xs = (-45.75, -34.58, -23.42, -12.25)
    for dx in div_xs:
        b.box((dx, H_MOUTH / 2.0, (HZ_BACK + HZ_FRONT) / 2.0), (0.50, H_MOUTH, HZ_FRONT - HZ_BACK),
              m["concrete"], solid=True)
        # Concrete column pedestals & tall steel H-columns supporting the sloped roof (front & rear)
        b.box((dx, 0.50, ROOF_Z1 - 0.40), (0.56, 1.00, 0.56), m["concrete_dark"], solid=True)
        b.box((dx, 3.85, ROOF_Z1 - 0.40), (0.28, 5.75, 0.28), m["steel_beam"], solid=True)
        b.box((dx, 4.48, HZ_BACK), (0.28, 1.84, 0.28), m["steel_beam"], solid=True)
        # Sloped steel roof rafter beam spanning front column to rear column
        b.beam((dx, ROOF_Y_FRONT - 0.18, ROOF_Z1 - 0.35), (dx, ROOF_Y_BACK - 0.14, ROOF_Z0 + 0.45),
               0.22, 0.30, m["steel_beam"])

    # Three transfer hoppers between the four divider walls
    for i in range(3):
        bx0 = div_xs[i] + 0.25
        bx1 = div_xs[i + 1] - 0.25
        bcx = (bx0 + bx1) / 2.0
        bw = bx1 - bx0
        # Front concrete tipping wall (y = 0.00..1.70 m, solid=True) with heavy yellow steel bumper curb
        b.box((bcx, 0.85, HZ_FRONT), (bw, 1.70, 0.44), m["concrete"], solid=True)
        b.box((bcx, 1.82, HZ_FRONT + 0.06), (bw, 0.24, 0.34), m["safety_yellow"], solid=True)
        # Lower concrete wheel-stop bumper at ground level (z = -20.55, keeps backing truck tyres off wall)
        b.box((bcx, 0.16, HZ_FRONT + 0.46), (bw - 0.80, 0.32, 0.36), m["concrete_kerb"], solid=True)
        # Recessed dark transfer hopper pit floor (y = 0.00..0.35 m, solid=True)
        b.box((bcx, 0.18, (HZ_BACK + HZ_FRONT) / 2.0), (bw, 0.36, HZ_FRONT - HZ_BACK - 0.44),
              m["pit_dark"], solid=True)
        # Sloped steel/concrete funnel cheeks inside the hopper guiding refuse into the pit
        front_chute = [(bx0 + 0.1, HZ_FRONT - 0.22), (bx1 - 0.1, HZ_FRONT - 0.22),
                       (bx1 - 0.1, HZ_FRONT - 2.40), (bx0 + 0.1, HZ_FRONT - 2.40)]
        b.slab(front_chute, 0.35, 1.72, m["scale_steel"], solid=True,
               top_y=[1.72, 1.72, 0.42, 0.42])
        back_chute = [(bx0 + 0.1, HZ_BACK + 2.20), (bx1 - 0.1, HZ_BACK + 2.20),
                      (bx1 - 0.1, HZ_BACK + 0.24), (bx0 + 0.1, HZ_BACK + 0.24)]
        b.slab(back_chute, 0.35, 1.95, m["scale_steel"], solid=True,
               top_y=[0.42, 0.42, 1.95, 1.95])
        # Painted yellow truck bay guide stripes on concrete approach apron
        for sx in (bx0 + 0.90, bx1 - 0.90):
            b.box((sx, 0.056, -15.6), (0.16, 0.03, 9.2), m["safety_yellow"])

    # One continuous sloped steel shed roof covering all three transfer hoppers
    hroof_outline = [
        (HX0 - 0.40, ROOF_Z1),
        (HX1 + 0.40, ROOF_Z1),
        (HX1 + 0.40, ROOF_Z0),
        (HX0 - 0.40, ROOF_Z0),
    ]
    b.slab(hroof_outline, ROOF_Y_BACK, ROOF_Y_FRONT + 0.16, m["roof_galv"], solid=True,
           bottom_y=[ROOF_Y_FRONT, ROOF_Y_FRONT, ROOF_Y_BACK, ROOF_Y_BACK],
           top_y=[ROOF_Y_FRONT + 0.16, ROOF_Y_FRONT + 0.16, ROOF_Y_BACK + 0.16, ROOF_Y_BACK + 0.16])
    # Longitudinal steel fascia & purlins along front eave + blank overhead transfer bay sign_panel
    b.box(((HX0 + HX1) / 2.0, ROOF_Y_FRONT - 0.04, ROOF_Z1 + 0.04), (HX1 - HX0 + 0.90, 0.38, 0.08),
          m["tin_green_dk"])
    b.box(((HX0 + HX1) / 2.0, ROOF_Y_FRONT - 0.04, ROOF_Z1 + 0.10), (7.20, 0.62, 0.05), m["sign_panel"])
    # Three transverse roof purlin ribs on top for clean silhouette
    for rz_frac in (0.20, 0.50, 0.80):
        rz = ROOF_Z0 + (ROOF_Z1 - ROOF_Z0) * rz_frac
        ry = ROOF_Y_BACK + (ROOF_Y_FRONT - ROOF_Y_BACK) * rz_frac
        b.box(((HX0 + HX1) / 2.0, ry - 0.14, rz), (HX1 - HX0 + 0.4, 0.18, 0.14), m["steel_beam"])

    # =========================================================================
    # 5. BRUSH PIT BEHIND 2.55 m EARTH BERM, PUSH-PAD & EMERGENCY SAND HOPPER
    # =========================================================================
    # U-shaped earth berm (~2.55 m high, 6.4 m base, 1.8 m crest) wrapping north, east & west
    # of the brush pit (x = 22..48, z = -29..-10), leaving south-west mouth open to the push-pad.
    berm_sec = [(-3.20, 0.0), (3.20, 0.0), (1.05, 2.55), (-1.05, 2.55)]
    berm_faces = {1: m["berm_grass"], 2: m["berm_grass"], 3: m["earth_berm"]}
    berm_path = [
        (22.5, -11.5),
        (22.5, -24.5),
        (26.5, -28.5),
        (43.5, -28.5),
        (47.5, -24.5),
        (47.5, -11.5),
    ]
    b.extrude(berm_path, berm_sec, m["earth_berm"], solid=True, faces=berm_faces)
    # Tapered earth nose slopes closing both open south ends of the U-shaped berm cleanly to grade
    for bx_end in (22.5, 47.5):
        nose_pts = [(bx_end - 3.20, -7.8), (bx_end + 3.20, -7.8),
                    (bx_end + 3.20, -11.5), (bx_end - 3.20, -11.5)]
        b.slab(nose_pts, 0.0, 2.55, m["earth_berm"], solid=True,
               top_y=[0.04, 0.04, 0.04, 0.04])
        crest_pts = [(bx_end - 1.05, -7.8), (bx_end + 1.05, -7.8),
                     (bx_end + 1.05, -11.5), (bx_end - 1.05, -11.5)]
        b.slab(crest_pts, 0.0, 2.55, m["berm_grass"], solid=True,
               top_y=[0.04, 0.04, 2.55, 2.55])
        # Side cheeks sloping smoothly from crest nose down to outer/inner toes
        for side in (-1, 1):
            x_in = bx_end + side * 1.05
            x_out = bx_end + side * 3.20
            x0, x1 = min(x_in, x_out), max(x_in, x_out)
            h_lo = 2.55 if abs(x0 - x_in) < 1e-4 else 0.04
            h_hi = 2.55 if abs(x1 - x_in) < 1e-4 else 0.04
            cheek = [(x0, -7.8), (x1, -7.8), (x1, -11.5), (x0, -11.5)]
            b.slab(cheek, 0.0, 2.55, m["earth_berm"], solid=True,
                   top_y=[0.04, 0.04, h_hi, h_lo])

    # Dark mulch / chipped bark floor lining the wide shallow brush hollow
    b.box((35.0, 0.028, -18.5), (19.0, 0.056, 14.5), m["mulch_dark"])

    # Heap of wind-split limbs, brush mounds, and stacked logs inside the brush pit
    # Base brush mounds (faceted prisms grounded at y = 0.04)
    for mx, mz, mw, md, mh, mmat in (
        (35.5, -20.5, 11.0, 7.2, 2.05, m["brush_dry"]),
        (31.0, -18.0, 7.6, 6.0, 1.65, m["mulch_dark"]),
        (40.2, -18.5, 6.8, 5.8, 1.75, m["brush_dry"]),
        (35.0, -15.2, 8.2, 4.6, 1.20, m["mulch_dark"]),
    ):
        b.seen.prism((mx, -mz, 0.04, mw, md), (mx + 0.4, -mz - 0.3, mh, mw * 0.42, md * 0.40), mmat)
    # Criss-crossing wind-split tree limbs & logs emerging from the brush heap (grounded or embedded)
    limbs = [
        ((28.0, 0.25, -15.0), (34.5, 2.25, -20.8), 0.26, m["bark_dark"]),
        ((31.2, 0.20, -13.8), (37.8, 2.10, -19.5), 0.22, m["bark_grey"]),
        ((38.5, 0.22, -14.2), (33.0, 2.35, -21.2), 0.24, m["bark_dark"]),
        ((42.2, 0.28, -15.8), (36.4, 2.05, -22.4), 0.28, m["bark_grey"]),
        ((29.5, 0.85, -19.5), (36.2, 2.45, -18.2), 0.18, m["wood_split"]),
        ((34.0, 1.10, -22.5), (41.0, 2.30, -17.4), 0.20, m["bark_dark"]),
        ((32.5, 1.25, -17.2), (39.2, 2.15, -21.6), 0.16, m["bark_grey"]),
        ((27.8, 0.20, -17.5), (32.8, 1.85, -21.5), 0.19, m["bark_dark"]),
        ((41.5, 0.25, -19.2), (37.5, 2.40, -16.8), 0.17, m["wood_split"]),
        ((34.8, 0.30, -13.2), (36.0, 1.65, -17.5), 0.21, m["bark_dark"]),
        ((30.0, 0.90, -16.4), (34.4, 2.55, -20.0), 0.14, m["bark_grey"]),
        ((37.2, 1.30, -19.0), (42.8, 1.90, -21.0), 0.15, m["bark_dark"]),
        ((33.4, 1.60, -20.2), (35.8, 2.68, -22.0), 0.12, m["wood_split"]),
        ((39.0, 1.45, -17.6), (35.2, 2.58, -19.4), 0.13, m["bark_grey"]),
    ]
    for pa, pb, thick, lmat in limbs:
        b.seen.beam(bl(pa), bl(pb), thick, thick, lmat, end_width=thick * 0.65, end_height=thick * 0.65)
    # Soft collider over the brush heap core so vehicles bump into the massive pile
    b.hit((35.5, 0.90, -19.2), (13.0, 1.80, 8.2))

    # Two concrete ecology push-blocks edging the gravel loader push-pad
    for ex in (5.0, 7.6):
        b.box((ex, 0.42, -24.8), (2.40, 0.84, 0.84), m["concrete_dark"], solid=True)

    # --- 5b. Emergency Sand Hopper on Steel Legs (beside the brush pit, x = +14.5, z = -18.5) ---
    # What Albert Mellock dumps on a hissing lithium battery: raised 1.95 m clear so a loader bucket
    # or wheelbarrow fits underneath the discharge chute.
    SHX, SHZ = 14.50, -18.50
    LEG_OFF = 1.42
    # Four concrete footing pads & braced yellow/steel angle legs (solid=True)
    for lx in (-LEG_OFF, LEG_OFF):
        for lz in (-LEG_OFF, LEG_OFF):
            b.box((SHX + lx, 0.12, SHZ + lz), (0.48, 0.24, 0.48), m["concrete_dark"], solid=True)
            b.box((SHX + lx, 2.18, SHZ + lz), (0.16, 3.92, 0.16), m["steel_beam"], solid=True)
    # Horizontal frame girts & side X-braces (keep front +Z and back -Z open beneath y = 1.95 for loader!)
    for side in (-1, 1):
        # East & west side girts + X-bracing
        b.box((SHX + side * LEG_OFF, 1.45, SHZ), (0.09, 0.10, 2.84), m["steel_beam"])
        b.box((SHX + side * LEG_OFF, 3.00, SHZ), (0.12, 0.14, 2.84), m["steel_beam"])
        b.beam((SHX + side * LEG_OFF, 0.28, SHZ - LEG_OFF), (SHX + side * LEG_OFF, 2.95, SHZ + LEG_OFF),
               0.06, 0.06, m["steel_beam"])
        b.beam((SHX + side * LEG_OFF, 0.28, SHZ + LEG_OFF), (SHX + side * LEG_OFF, 2.95, SHZ - LEG_OFF),
               0.06, 0.06, m["steel_beam"])
        # North & south upper rim girts (at y = 3.00 m, leaving 2.84 m wide x 1.95 m tall loader drive-under!)
        b.box((SHX, 3.00, SHZ + side * LEG_OFF), (2.84, 0.14, 0.12), m["steel_beam"])

    # Square upper steel sand bin (3.00 x 3.00 m, y = 3.05..4.25 m, solid=True) + red/white emergency band
    b.box((SHX, 3.65, SHZ), (3.04, 1.20, 3.04), m["hopper_yel"], solid=True)
    b.box((SHX, 3.95, SHZ), (3.10, 0.24, 3.10), m["safety_red"])
    b.box((SHX, 4.27, SHZ), (3.16, 0.08, 3.16), m["steel_beam"])  # top lip rim
    # Inverted pyramidal funnel (y = 2.00..3.05 m) & steel discharge chute + slide-gate handle
    b.seen.prism((SHX, -SHZ, 2.00, 0.62, 0.62), (SHX, -SHZ, 3.06, 2.96, 2.96), m["hopper_yel"])
    b.box((SHX, 1.90, SHZ), (0.66, 0.24, 0.66), m["steel_beam"])
    b.beam((SHX + 0.32, 1.92, SHZ), (SHX + 1.15, 1.72, SHZ), 0.05, 0.05, m["safety_red"])  # slide-gate lever
    # Visible pale-tan dry sand crest inside the open hopper top & spilled sand cone on pad below
    b.seen.prism((SHX, -SHZ, 4.22, 2.75, 2.75), (SHX, -SHZ, 4.62, 0.75, 0.75), m["sand_dry"])
    b.seen.lathe((SHX, -SHZ), [(0.04, 0.92), (0.28, 0.42), (0.44, 0.0)], 8, m["sand_dry"])
    # Side steel inspection ladder on west face (rails & rungs >= 4 cm, grounded on footing)
    for lz in (-0.24, 0.24):
        b.box((SHX - 1.62, 2.24, SHZ + lz), (0.05, 4.24, 0.05), m["steel_beam"])
    for ry in (0.45, 0.85, 1.25, 1.65, 2.05, 2.45, 2.85, 3.25, 3.65, 4.05):
        b.box((SHX - 1.62, ry, SHZ), (0.04, 0.04, 0.48), m["steel_beam"])
    # Emergency sand hopper sign_panel facing south (+Z)
    b.box((SHX, 3.45, SHZ + 1.56), (1.76, 0.48, 0.05), m["sign_panel"])

    notes = (
        "Oxgate Municipal Transfer & Brush Yard (`oxgate_dump`, 110 x 70 m, +Z gate on Bottom Road): "
        "south-east gate lane with swung-open movable iron pipe gate (`gate` + `gate-colonly` pivoted "
        "at east hinge post (43.60, 0.85, 32.50)), flush 3.6 x 12.0 m platform truck scale, walkable "
        "green corrugated-tin gate shack (3.2 x 4.2 m, open 1.02 x 2.12 m south door with concrete step, "
        "driver-side east sliding receipt window, interior counter & scale terminal, blank `sign_panel`), "
        "and two concrete Jersey barriers narrowing the exit throat to 4.6 m. South-west 34 x 12 m "
        "concrete tipping deck (1.50 m up) climbed by a 17.0 m earth ramp (1:11.33 slope, smooth "
        "walkable & drivable) with yellow tipping kerb and four hollow open-top 6.5 x 2.4 x 1.8 m "
        "roll-off bins (scrap iron, asphalt shingles, flattened cardboard, bulky waste). North-west "
        "three covered concrete transfer hoppers (2.05 m mouth height) under one sloped steel roof "
        "(6.8 m front clearance). North-east wide brush hollow behind a 2.55 m U-shaped earth berm "
        "filled with wind-split limbs, opening onto the compacted gravel loader push-pad and the "
        "elevated emergency sand hopper on four braced steel legs."
    )
    record = oc.export("oxgate_dump", [b.seen, b.solid, gate, gate_col], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    gate_col.obj.hide_render = True
    gate_col.obj.hide_viewport = True
    oc.preview("oxgate_dump", record["size_m"])
    return record


if __name__ == "__main__":
    build()
