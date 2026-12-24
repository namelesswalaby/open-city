"""Oxgate North-Door Scrapyard & Auto Recycler (`oxgate_scrapyard`, PACK.md 18 December, morning).

Chosen (gate, rail-loading back wall & driveable bale stack):
  * Footprint 70.0 x 50.0 m (X: -35..+35 m, Z: -25..+25 m), origin on ground at middle,
    +Z is its gate.
  * Corrugated galvanized/weathered-steel perimeter fence (2.40 m high, `solid-colonly`)
    encloses the entire yard except for the 9.0 m wide sliding gate opening on +Z (x = +12..+21)
    and the 26 m concrete rear retaining wall of the 3.10 m gondola-height loading deck along -Z
    (so the material handler or a loader can dump straight into a rail gondola outside -Z without
    a sheet fence blocking the drop). The sliding gate (`gate` + child `gate-colonly`) is built
    slid open along the inside of the front fence (x = +3..+12) so pickups drive straight onto
    the scale while the game can slide `gate` +9.0 m along X to close the yard.
  * Trailer office on concrete blocks (9.0 x 3.2 m, floor y = 0.56 m) stands just west (driver
    side) of the flush drivable 3.2 x 8.5 m pickup platform scale, reached by three steps with
    dual steel handrails to a walkable 1.05 x 2.10 m doorway, with an east scale payout window.
  * Static tracked material handler stands near the center of the yard (x = -2.0, z = -3.0) with
    its elevated hydraulic cab 3.00 m off the ground, boom raised high, and a 1.60 m round
    electromagnet hanging over the central mixed-iron scrap heaps.
  * Industrial car baler (9.2 x 3.2 m steel box with hydraulic ram and hinged compression lid
    propped open) stands in the west-south yard beside a stepped stack of 10 crushed car bales
    (rising 0.55 -> 1.15 -> 1.75 -> 2.40 m on the east edge with `solid-colonly` so a player can
    genuinely drive onto the bale stack). Five dead scrap cars wait along the south-west fence,
    three hollow dump-style roll-off bins line the east wall, and the 3.10 m gondola-height
    loading deck along -Z is climbed via a smooth 24 m drivable ramp.
  * Collider (`solid-colonly`): fence, sliding gate, office, material handler body, baler,
    stepped bale stack, three bins, loading deck/ramp, and flush drivable pickup scale.

Run with:  python3 art/build.py oxgate_scrapyard
Writes mods/base/models/oxgate_scrapyard.glb and art/data/oxgate_scrapyard.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "yard_dirt": "#6d604e",
    "gravel_lane": "#8d877b",
    "concrete": "#b0ada5",
    "concrete_dk": "#87847c",
    "fence_galv": "#969ea4",
    "fence_rust": "#7c6758",
    "steel_dark": "#33383e",
    "trailer_beige": "#cfc6b0",
    "trailer_trim": "#5e4634",
    "glass_dark": "#2d3f49",
    "scale_steel": "#52585e",
    "safety_yellow": "#dfb128",
    "handler_yel": "#d49a24",
    "handler_char": "#3b3e42",
    "magnet_red": "#b8332a",
    "baler_orange": "#c45c26",
    "baler_dark": "#3d4248",
    "scrap_iron": "#5b5552",
    "scrap_rust": "#864c34",
    "scrap_galv": "#8e949a",
    "fridge_white": "#e2dfd6",
    "car_red": "#9e3b35",
    "car_blue": "#3f5d78",
    "car_green": "#4a664e",
    "car_tan": "#9c8767",
    "car_silver": "#9ca2a8",
    "bin_blue": "#3d596e",
    "bin_olive": "#58614c",
    "bin_rust": "#784c3a",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("fence_galv", "scale_steel", "glass_dark", "handler_yel", "baler_orange", "fridge_white")
    m = {k: oc.mat(k, v, rough=0.40 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_scrapyard")
    b.first = m["concrete"]

    # =========================================================================
    # 1. YARD GROUND APRONS (70 x 50 m: X -35..+35, Z -25..+25)
    # =========================================================================
    b.box((0.0, 0.018, 0.0), (69.0, 0.036, 49.0), m["yard_dirt"])
    # Non-overlapping gravel entry lane & central working pad
    b.box((16.5, 0.025, 13.5), (10.0, 0.050, 22.0), m["gravel_lane"])
    b.box((-3.0, 0.025, -4.5), (46.0, 0.050, 14.0), m["gravel_lane"])
    # Concrete pads under baler & east roll-off bins
    b.box((-20.0, 0.028, 10.0), (12.5, 0.056, 6.2), m["concrete_dk"])
    b.box((29.5, 0.028, -4.5), (5.0, 0.056, 25.0), m["concrete_dk"])

    # =========================================================================
    # 2. CORRUGATED SHEET PERIMETER FENCE (2.40 m HIGH) & WIDE SLIDING GATE
    # =========================================================================
    FH = 2.40
    # West fence (x = -34.4, z = -24.4..+24.4)
    b.box((-34.4, FH / 2.0, 0.0), (0.14, FH, 48.8), m["fence_galv"], solid=True)
    # East fence (x = +34.4, z = -24.4..+24.4)
    b.box((34.4, FH / 2.0, 0.0), (0.14, FH, 48.8), m["fence_galv"], solid=True)
    # North (-Z) fence east of the 3.10 m concrete gondola loading deck (x = -7.0..+34.4)
    b.box((13.7, FH / 2.0, -24.4), (41.4, FH, 0.14), m["fence_galv"], solid=True)
    # South (+Z) front fence split around 9.0 m sliding gate opening (x = +12.0..+21.0)
    b.box((-11.2, FH / 2.0, 24.4), (46.4, FH, 0.14), m["fence_galv"], solid=True)
    b.box((27.7, FH / 2.0, 24.4), (13.4, FH, 0.14), m["fence_galv"], solid=True)
    # Vertical steel fence posts & occasional weathered-rust corrugated panels for texture
    for px in range(-34, 35, 6):
        if px < 11 or px > 21:
            b.box((px, FH / 2.0, 24.48), (0.10, FH + 0.08, 0.10), m["steel_dark"])
        if px >= -6:
            b.box((px, FH / 2.0, -24.48), (0.10, FH + 0.08, 0.10), m["steel_dark"])
    for pz in range(-24, 25, 6):
        b.box((-34.48, FH / 2.0, pz), (0.10, FH + 0.08, 0.10), m["steel_dark"])
        b.box((34.48, FH / 2.0, pz), (0.10, FH + 0.08, 0.10), m["steel_dark"])
    # Weathered rust patch panels along the front corrugated fence (4 cm proud)
    for rx in (-26.0, -14.0, -2.0, 25.0):
        b.box((rx, FH / 2.0, 24.48), (4.2, FH - 0.10, 0.05), m["fence_rust"])
    # Gate guide posts (x = +11.9 and +21.1) & overhead steel sliding track rail
    for gx in (11.90, 21.10):
        b.box((gx, 1.38, 24.4), (0.24, 2.76, 0.24), m["safety_yellow"], solid=True)
    b.box((11.8, 2.58, 24.18), (18.8, 0.14, 0.16), m["steel_dark"])  # sliding gate track beam
    # Prominent blank scrapyard `sign_panel` mounted on front fence beside gate (x = +27.7)
    b.box((27.7, 1.85, 24.54), (6.40, 1.10, 0.08), m["steel_dark"])
    b.box((27.7, 1.85, 24.60), (6.10, 0.90, 0.05), m["sign_panel"])

    # Separate named part `gate` (+ child `gate-colonly`) built SLID OPEN along inside of front fence
    # (x = +2.8..+11.8, z = +24.15) so vehicles drive straight in; game slides +9.0 m along X to close.
    gate_origin = bl((11.80, 1.22, 24.15))
    gate = oc.Part("gate", origin=gate_origin, parent=b.seen)
    gate_col = oc.Part("gate-colonly", origin=gate_origin, parent=gate)
    gate.box(bl((7.30, 1.24, 24.15)), (9.00, 0.10, 2.28), m["fence_rust"])
    for gy in (0.20, 1.24, 2.34):
        gate.box(bl((7.30, gy, 24.15)), (9.06, 0.14, 0.09), m["steel_dark"])
    for gx in (2.82, 5.80, 8.80, 11.78):
        gate.box(bl((gx, 1.24, 24.15)), (0.09, 0.14, 2.32), m["steel_dark"])
    gate_col.box(bl((7.30, 1.24, 24.15)), (9.00, 0.16, 2.36), b.first)

    # =========================================================================
    # 3. TRAILER OFFICE ON BLOCKS (3 STEPS + DOOR) & FLUSH PICKUP PLATFORM SCALE
    # =========================================================================
    # Office trailer (9.0 x 3.2 m, X: +8.6..+11.8, Z: +10.0..+19.0, floor y = 0.56 m)
    OX, OZ = 10.20, 14.50
    OW, OD = 3.20, 9.00
    OY0 = 0.56     # trailer floor height (3 x 0.18 m steps up!)
    OY1 = 3.06     # trailer roof height
    OT = 0.16

    # Six concrete cinder-block piers under steel trailer frame (`solid=True`)
    for px in (OX - 1.15, OX + 1.15):
        for pz in (OZ - 3.6, OZ, OZ + 3.6):
            b.box((px, 0.22, pz), (0.44, 0.44, 0.44), m["concrete_dk"], solid=True)
    b.box((OX, 0.48, OZ), (OW - 0.10, 0.16, OD - 0.10), m["steel_dark"], solid=True)
    # Trailer floor slab (y = 0.50..0.58 m) & roof slab (y = 2.98..3.14 m)
    b.box((OX, OY0, OZ), (OW, 0.08, OD), m["concrete"], solid=True)
    b.box((OX, OY1, OZ), (OW + 0.16, 0.16, OD + 0.16), m["fence_galv"], solid=True)
    # Walkable trailer walls (`solid=True`):
    # South wall (+Z, z = +18.92): open walkable door (1.06 x 2.10 m clear, x = OX)
    b.wall("x", OZ + OD / 2.0 - OT / 2.0, OX - OW / 2.0, OX + OW / 2.0, OY1, m["trailer_beige"],
           gaps=[(OX, 1.06, OY0, OY0 + 2.10)], thick=OT, bottom=OY0, solid=True)
    # North wall (-Z, z = +10.08): small yard window
    b.wall("x", OZ - OD / 2.0 + OT / 2.0, OX - OW / 2.0, OX + OW / 2.0, OY1, m["trailer_beige"],
           gaps=[(OX, 1.20, 1.45, 2.35)], thick=OT, bottom=OY0, solid=True)
    b.box((OX, 1.90, OZ - OD / 2.0 + OT / 2.0), (1.16, 0.86, 0.05), m["glass_dark"], solid=True)
    # West wall (-X, x = +8.68): solid with window overlooking baler
    b.wall("z", OX - OW / 2.0 + OT / 2.0, OZ - OD / 2.0 + OT, OZ + OD / 2.0 - OT, OY1, m["trailer_beige"],
           gaps=[(OZ, 1.60, 1.45, 2.35)], thick=OT, bottom=OY0, solid=True)
    b.box((OX - OW / 2.0 + OT / 2.0, 1.90, OZ), (0.05, 0.86, 1.56), m["glass_dark"], solid=True)
    # East wall (+X, x = +11.72, facing pickup scale): scale-payout sliding window (1.80 x 0.90 m)
    b.wall("z", OX + OW / 2.0 - OT / 2.0, OZ - OD / 2.0 + OT, OZ + OD / 2.0 - OT, OY1, m["trailer_beige"],
           gaps=[(OZ, 1.80, 1.40, 2.30)], thick=OT, bottom=OY0, solid=True)
    b.box((OX + OW / 2.0 - OT / 2.0, 1.85, OZ - 0.42), (0.05, 0.86, 0.88), m["glass_dark"])
    b.box((OX + OW / 2.0 + 0.12, 1.38, OZ), (0.28, 0.06, 1.90), m["scale_steel"])  # payout ledge
    # Brown horizontal accent stripe (broken cleanly at open south doorway!) & front rain canopy + sign_panel
    b.box((OX - 1.07, 0.72, OZ + OD / 2.0 + 0.02), (1.06, 0.22, 0.04), m["trailer_trim"])
    b.box((OX + 1.07, 0.72, OZ + OD / 2.0 + 0.02), (1.06, 0.22, 0.04), m["trailer_trim"])
    b.box((OX, OY1 - 0.12, OZ + OD / 2.0 + 0.55), (1.80, 0.10, 1.10), m["trailer_trim"], solid=True)
    b.box((OX, 2.82, OZ + OD / 2.0 + 0.05), (2.20, 0.36, 0.05), m["sign_panel"])
    # Swung-open office door leaf & interior scale-readout desk
    b.box((OX - 0.56, OY0 + 1.04, OZ + OD / 2.0 - 0.56), (0.06, 2.04, 0.92), m["trailer_trim"])
    b.box((OX + 1.00, OY0 + 0.46, OZ), (0.72, 0.88, 2.60), m["trailer_trim"], solid=True)
    b.box((OX + 0.96, OY0 + 1.04, OZ - 0.40), (0.32, 0.30, 0.36), m["steel_dark"])

    # Three timber-and-steel entry steps up to south trailer door (`solid=True`) with dual handrails!
    # Landing (z = 19.00..20.00, y = 0.54) + 3 steps descending to +Z (0.54 -> 0.36 -> 0.18 -> 0.00)
    b.box((OX, 0.27, 19.50), (1.56, 0.54, 1.00), m["trailer_trim"], solid=True)
    b.box((OX, 0.18, 20.16), (1.56, 0.36, 0.32), m["trailer_trim"], solid=True)
    b.box((OX, 0.09, 20.48), (1.56, 0.18, 0.32), m["trailer_trim"], solid=True)
    # Dual steel handrails on both sides of the landing and 3 steps (>= 4.5 cm)
    for side in (-0.74, 0.74):
        rx = OX + side
        b.box((rx, 0.98, 19.06), (0.05, 0.92, 0.05), m["steel_dark"])
        b.box((rx, 0.98, 19.96), (0.05, 0.92, 0.05), m["steel_dark"])
        b.box((rx, 0.58, 20.60), (0.05, 0.96, 0.05), m["steel_dark"])
        b.box((rx, 1.44, 19.51), (0.05, 0.05, 0.96), m["steel_dark"])
        b.beam((rx, 1.44, 19.96), (rx, 1.04, 20.62), 0.05, 0.05, m["steel_dark"])

    # Flush Platform Scale for Pickups right beside the office (x = +16.5, z = +14.5, 3.2 x 8.5 m)
    SCX, SCZ = 16.50, 14.50
    b.box((SCX, 0.025, SCZ), (3.50, 0.05, 9.20), m["concrete"], solid=True)
    b.box((SCX, 0.036, SCZ), (3.16, 0.044, 8.50), m["scale_steel"], solid=True)
    for side in (-1, 1):
        b.box((SCX + side * 1.66, 0.11, SCZ), (0.14, 0.14, 8.50), m["safety_yellow"], solid=True)

    # =========================================================================
    # 4. TRACKED MATERIAL HANDLER (CAB 3.0 m UP, BOOM RAISED, ROUND MAGNET)
    # =========================================================================
    MHX, MHZ = -2.0, -3.5
    # Twin heavy steel crawler tracks (4.8 m long x 3.4 m wide stance, y = 0.00..1.05 m, solid=True)
    for side in (-1.30, 1.30):
        b.box((MHX + side, 0.52, MHZ), (0.76, 1.04, 4.80), m["handler_char"], solid=True)
        for wz in (-2.05, 2.05):
            b.seen.disc(bl((MHX + side, 0.52, MHZ + wz)), 0.52, 0.72, m["steel_dark"], axis="x", sides=8)
    # Carbody undercarriage & slew ring
    b.box((MHX, 0.72, MHZ), (2.20, 0.56, 2.60), m["steel_dark"], solid=True)
    # Rotating upper house & heavy rear counterweight (y = 1.10..2.75 m, solid=True)
    b.box((MHX, 1.92, MHZ + 0.45), (3.10, 1.60, 4.40), m["handler_yel"], solid=True)
    b.box((MHX, 1.88, MHZ + 2.55), (3.16, 1.52, 0.90), m["handler_char"], solid=True)  # counterweight
    b.box((MHX + 0.90, 2.95, MHZ + 1.40), (0.20, 0.65, 0.20), m["steel_dark"])         # exhaust stack
    # Hydraulic parallelogram cab-riser arms lifting the operator cab to EXACT 3.00 m off ground!
    for arm_z in (-0.85, -1.35):
        b.beam((MHX - 0.85, 1.80, MHZ + arm_z + 0.70), (MHX - 0.95, 3.05, MHZ + arm_z - 0.35),
               0.18, 0.22, m["handler_char"])
    # Elevated operator cab (floor y = 3.00 m, roof y = 4.55 m, panoramic glass & steel FOPS guard!)
    CAB_X, CAB_Z = MHX - 0.95, MHZ - 1.50
    b.box((CAB_X, 3.12, CAB_Z), (1.36, 0.24, 1.80), m["handler_char"], solid=True)
    b.box((CAB_X, 3.84, CAB_Z), (1.28, 1.24, 1.70), m["glass_dark"], solid=True)
    b.box((CAB_X, 4.52, CAB_Z), (1.42, 0.16, 1.92), m["handler_yel"], solid=True)
    # Cab corner pillars
    for cx in (-0.62, 0.62):
        for cz in (-0.82, 0.82):
            b.box((CAB_X + cx, 3.84, CAB_Z + cz), (0.09, 1.32, 0.09), m["handler_char"])
    # Raised high-reach scrap boom (main boom up from house to y = 9.40 m, stick reaching out to -Z/+X!)
    P_BASE = (MHX + 0.45, 2.35, MHZ - 0.40)
    P_KNUCKLE = (MHX + 3.10, 9.35, MHZ - 4.10)
    P_TIP = (MHX + 5.80, 7.60, MHZ - 6.80)
    b.beam(P_BASE, P_KNUCKLE, 0.46, 0.62, m["handler_yel"], solid=True)
    b.beam(P_KNUCKLE, P_TIP, 0.34, 0.44, m["handler_yel"], solid=True)
    # Twin hydraulic lift cylinders under main boom & stick cylinder on top
    b.beam((MHX + 0.45, 1.95, MHZ - 1.55), (MHX + 1.85, 5.70, MHZ - 2.40), 0.18, 0.18, m["steel_dark"])
    b.beam((MHX + 1.80, 7.20, MHZ - 2.45), (MHX + 4.30, 8.95, MHZ - 5.20), 0.14, 0.14, m["steel_dark"])
    # Three steel suspension chains hanging from boom tip down to round 1.65 m electromagnet!
    MAG_X, MAG_Y, MAG_Z = P_TIP[0], 4.65, P_TIP[2]
    b.beam(P_TIP, (MAG_X, MAG_Y + 1.15, MAG_Z), 0.10, 0.10, m["steel_dark"])
    for dx, dz in ((-0.55, 0.0), (0.28, -0.48), (0.28, 0.48)):
        b.beam((MAG_X, MAG_Y + 1.15, MAG_Z), (MAG_X + dx, MAG_Y + 0.20, MAG_Z + dz),
               0.055, 0.055, m["steel_dark"])
    # Heavy round red-and-black electromagnet disc (1.65 m diameter, 0.36 m thick)
    b.seen.disc(bl((MAG_X, MAG_Y, MAG_Z)), 0.84, 0.34, m["magnet_red"], axis="z", sides=12)
    b.seen.disc(bl((MAG_X, MAG_Y - 0.16, MAG_Z)), 0.86, 0.08, m["steel_dark"], axis="z", sides=12)
    b.hit((MAG_X, MAG_Y - 0.015, MAG_Z), (1.36, 0.37, 1.36))      # (the magnet, as one block)

    # =========================================================================
    # 5. CAR BALER (9.2 x 3.2 m WITH HINGED LID) & STEPPED DRIVABLE BALE STACK
    # =========================================================================
    BLX, BLZ = -20.0, 10.0
    # Heavy steel baler crushing trough (9.2 x 3.2 x 2.20 m, solid=True)
    b.box((BLX, 0.30, BLZ), (9.20, 0.60, 3.20), m["baler_dark"], solid=True)     # base & ram bed
    b.box((BLX, 1.38, BLZ + 1.44), (9.20, 1.60, 0.32), m["baler_orange"], solid=True)  # south side wall
    b.box((BLX, 1.38, BLZ - 1.44), (9.20, 1.60, 0.32), m["baler_orange"], solid=True)  # north hinge wall
    b.box((BLX - 4.42, 1.38, BLZ), (0.36, 1.60, 2.56), m["baler_orange"], solid=True)  # west discharge gate
    # East hydraulic main-ram housing & hydraulic power pack
    b.box((BLX + 3.60, 1.48, BLZ), (2.20, 1.80, 2.70), m["baler_dark"], solid=True)
    # External vertical steel stiffener ribs along south side
    for rx in (-3.6, -2.0, -0.4, 1.2, 2.8):
        b.box((BLX + rx, 1.38, BLZ + 1.64), (0.16, 1.56, 0.14), m["baler_dark"])
    # Hinged steel compression lid propped open at ~52 deg along the north rim (`solid=True`)
    b.beam((BLX - 1.10, 2.18, BLZ - 1.45), (BLX - 1.10, 4.10, BLZ - 2.85),
           6.60, 0.24, m["baler_orange"], solid=True)
    # Operator pulpit & control pedestal on west side
    b.box((BLX - 5.20, 1.10, BLZ + 0.80), (0.76, 1.16, 0.72), m["baler_dark"], solid=True)

    # Stepped Stack of 10 Baled Crushed Cars beside the baler (X: -24..-15, Z: -1..+4)
    # Stepped cleanly on the east side (0.62 -> 1.24 -> 1.86 -> 2.48 m) with solid=True so players
    # CAN actually drive a vehicle up onto the bale stack!
    bale_specs = [
        # Bottom tier (y = 0.00..0.62 m) — broad footprint extending east as drive-on terrace
        (-22.4, 0.31, 1.2, 2.2, 0.62, 1.5, m["car_red"]),
        (-20.0, 0.31, 1.2, 2.2, 0.62, 1.5, m["car_blue"]),
        (-17.6, 0.31, 1.2, 2.2, 0.62, 1.5, m["car_green"]),
        (-15.3, 0.24, 1.2, 2.2, 0.48, 1.5, m["car_silver"]),   # lowest east ramp-bale!
        (-22.4, 0.31, 2.8, 2.2, 0.62, 1.5, m["car_tan"]),
        (-20.0, 0.31, 2.8, 2.2, 0.62, 1.5, m["car_silver"]),
        (-17.6, 0.31, 2.8, 2.2, 0.62, 1.5, m["car_red"]),
        (-15.3, 0.24, 2.8, 2.2, 0.48, 1.5, m["car_blue"]),     # lowest east ramp-bale!
        # Second tier (y = 0.62..1.24 m)
        (-22.3, 0.93, 1.3, 2.1, 0.62, 1.45, m["car_blue"]),
        (-19.9, 0.93, 1.3, 2.1, 0.62, 1.45, m["car_tan"]),
        (-17.7, 0.88, 2.0, 2.1, 0.54, 2.60, m["car_green"]),
        (-22.3, 0.93, 2.8, 2.1, 0.62, 1.45, m["car_red"]),
        (-19.9, 0.93, 2.8, 2.1, 0.62, 1.45, m["car_silver"]),
        # Third tier (y = 1.24..1.86 m)
        (-22.2, 1.55, 2.0, 2.1, 0.62, 2.75, m["car_silver"]),
        (-19.9, 1.50, 2.0, 2.1, 0.56, 2.75, m["car_red"]),
        # Top cap bale (y = 1.86..2.46 m)
        (-22.0, 2.16, 2.0, 2.1, 0.60, 1.60, m["car_green"]),
    ]
    for bx, by, bz, bw, bh, bd, bmat in bale_specs:
        b.box((bx, by, bz), (bw, bh, bd), bmat, solid=True)
        # Crushed dark metal fold stripe along side of each bale
        b.box((bx, by, bz + bd / 2.0 + 0.02), (bw - 0.16, 0.10, 0.04), m["scrap_iron"])

    # =========================================================================
    # 6. MIXED-IRON PILES, 5 DEAD CARS WAITING, 3 ROLL-OFF BINS & GONDOLA RAMP
    # =========================================================================
    # Three low mixed-iron scrap heaps (simple faceted lumps, NOT tiny parts) + 3 dead fridges
    heaps = [
        (4.5, -10.5, 9.4, 7.2, 2.15, m["scrap_iron"]),
        (-7.5, -11.0, 8.6, 6.4, 1.85, m["scrap_rust"]),
        (13.5, -8.5, 7.6, 5.8, 1.65, m["scrap_galv"]),
    ]
    for hx, hz, hw, hd, hh, hmat in heaps:
        b.seen.prism((hx, -hz, 0.04, hw, hd), (hx + 0.4, -hz - 0.2, hh, hw * 0.36, hd * 0.34), hmat)
        b.hit((hx, hh * 0.42, hz), (hw * 0.65, hh * 0.80, hd * 0.65))
    # Three white dead refrigerators/appliances tossed onto the scrap heaps
    for fx, fy, fz in ((3.2, 1.45, -8.6), (5.8, 1.15, -11.8), (12.4, 1.05, -7.2)):
        b.box((fx, fy, fz), (0.82, 0.76, 1.56), m["fridge_white"])
        b.box((fx, fy + 0.38, fz), (0.84, 0.04, 0.05), m["steel_dark"])

    # Row of 5 whole dead cars waiting for the baler along south-west fence (z = +19.8)
    car_mats = [m["car_red"], m["car_blue"], m["car_green"], m["car_tan"], m["car_silver"]]
    for i, cmat in enumerate(car_mats):
        cx = -28.0 + i * 5.6
        cz = 19.8
        # Simple low-poly hulk on flat tyres: lower body + cabin greenhouse + 4 tyres
        b.box((cx, 0.56, cz), (4.20, 0.68, 1.76), cmat, solid=True)
        b.box((cx - 0.15, 1.12, cz), (2.10, 0.48, 1.56), cmat, solid=True)
        b.box((cx - 0.15, 1.12, cz), (1.92, 0.38, 1.60), m["glass_dark"])
        for wx in (-1.30, 1.30):
            for wz in (-0.82, 0.82):
                b.seen.disc(bl((cx + wx, 0.28, cz + wz)), 0.28, 0.22, m["steel_dark"], axis="y", sides=8)

    # Three open roll-off bins (6.5 x 2.4 x 1.8 m, hollow solid=True) along the east fence (x = +29.5)
    for bz, bmat, fill_mat in (
        (4.0, m["bin_blue"], m["scrap_rust"]),
        (-4.5, m["bin_olive"], m["fridge_white"]),
        (-13.0, m["bin_rust"], m["scrap_iron"]),
    ):
        bx = 29.5
        BW, BD, BH = 2.40, 6.50, 1.80
        b.box((bx, 0.18, bz), (BW, 0.12, BD), bmat, solid=True)
        b.box((bx - BW / 2.0 + 0.05, 1.02, bz), (0.10, 1.56, BD), bmat, solid=True)
        b.box((bx + BW / 2.0 - 0.05, 1.02, bz), (0.10, 1.56, BD), bmat, solid=True)
        b.box((bx, 1.02, bz - BD / 2.0 + 0.05), (BW - 0.20, 1.56, 0.10), bmat, solid=True)
        b.box((bx, 1.02, bz + BD / 2.0 - 0.05), (BW - 0.20, 1.56, 0.10), bmat, solid=True)
        # Open perimeter top steel rim rails (leaving the bin top wide open!)
        b.box((bx - BW / 2.0, BH - 0.04, bz), (0.12, 0.09, BD + 0.08), m["steel_dark"])
        b.box((bx + BW / 2.0, BH - 0.04, bz), (0.12, 0.09, BD + 0.08), m["steel_dark"])
        b.box((bx, BH - 0.04, bz - BD / 2.0), (BW + 0.08, 0.09, 0.12), m["steel_dark"])
        b.box((bx, BH - 0.04, bz + BD / 2.0), (BW + 0.08, 0.09, 0.12), m["steel_dark"])
        b.seen.prism((bx, -bz, 0.24, 1.90, 5.80), (bx, -bz, 1.38, 1.00, 3.80), fill_mat)

    # Gondola-Height Rail Loading Deck & Ramp along the back (-Z, y = 3.10 m, solid=True!)
    # Concrete deck spans X = -34.2..-7.0 (27.2 m long), Z = -24.4..-17.6 (6.8 m deep), y = 3.10 m!
    DECK_Y = 3.10
    b.box((-20.6, DECK_Y / 2.0, -21.0), (27.2, DECK_Y, 6.8), m["concrete"], solid=True)
    # Yellow wheel-stop safety kerb along north rail-gondola drop edge (z = -24.22)
    b.box((-20.6, DECK_Y + 0.14, -24.22), (27.2, 0.28, 0.34), m["safety_yellow"], solid=True)
    # Smooth 24.0 m drivable concrete-and-earth ramp climbing westward (X = +17.0 -> -7.0, 1:7.74 slope!)
    ramp_pts = [(-7.0, -17.6), (17.0, -17.6), (17.0, -23.8), (-7.0, -23.8)]
    b.slab(ramp_pts, 0.0, DECK_Y, m["concrete_dk"], solid=True,
           top_y=[DECK_Y, 0.03, 0.03, DECK_Y])
    # Sloped earth shoulder along south edge of ramp & deck
    south_sh = [(-34.2, -15.4), (17.0, -15.4), (17.0, -17.6), (-34.2, -17.6)]
    b.slab(south_sh, 0.0, DECK_Y, m["yard_dirt"], solid=True,
           top_y=[0.03, 0.03, 0.03, DECK_Y - 0.08])

    notes = (
        "Oxgate North-Door Scrapyard & Auto Recycler (`oxgate_scrapyard`, 70 x 50 m, +Z gate): "
        "2.40 m corrugated galvanized/rusted perimeter fence with blank front `sign_panel` and "
        "wide 9.0 m movable sliding gate (`gate` + `gate-colonly`, built slid open for drive-in "
        "access); walkable trailer office on concrete blocks with 3 steps, dual handrails, open "
        "1.06 x 2.10 m door, and scale payout window beside a flush drivable 3.2 x 8.5 m pickup "
        "scale; static tracked material handler with elevated cab 3.0 m off the ground, raised "
        "boom, and 1.65 m hanging round electromagnet; 9.2 x 3.2 m steel car baler with propped "
        "hinged lid beside a stepped drivable stack of crushed car bales; three low mixed-iron & "
        "appliance heaps, five whole dead cars waiting, three hollow east roll-off bins, and a "
        "3.10 m gondola-height rear rail loading deck with 24 m drivable ramp."
    )
    record = oc.export("oxgate_scrapyard", [b.seen, b.solid, gate, gate_col], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    gate_col.obj.hide_render = True
    gate_col.obj.hide_viewport = True
    oc.preview("oxgate_scrapyard", record["size_m"])
    return record


if __name__ == "__main__":
    build()
