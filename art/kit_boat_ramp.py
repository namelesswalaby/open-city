"""Riverside Park Boat Ramp (`kit_boat_ramp`, PACK.md 17 December, night).

Chosen (upgrades the unplaced Dec 16 6 x 20 m ramp to the Dec 17 night 40 x 30 m riverside
park specification; zero `.tscn` references existed for the earlier model):
  * Footprint 40.0 x 30.0 m (X: -20.0..+20.0 m, Z: -14.8..+15.0 m), origin on bank/lot ground
    at middle (y = 0.00 m), water at -Z, park road entry at +Z.
  * Bank-to-water geometry: bank & gravel parking lot sit flush at y = 0.00 m; nominal river
    waterline sits at y = -0.85 m. The 5.00 m wide grooved concrete ramp (x = -17.0..-12.0 m)
    leaves a level concrete bank transition apron (z = -2.0..+0.6 m) and descends at exact
    1 in 7 (8.13 deg) from z = -2.00 m (y = 0.00 m) to z = -14.60 m (y = -1.80 m), crossing
    the -0.85 m waterline at z = -7.95 m and running 6.65 m horizontally under water (0.95 m
    submerged depth at toe; even if placed with a -1.00 m waterline it still runs 5.60 m
    submerged).
  * Floating dock (1.80 m wide x 6.40 m long, x = -11.85..-10.05 m, z = -14.50..-8.10 m) sits
    15 cm east of the ramp kerb at deck height y = -0.49 m on six black HDPE pontoon floats
    straddling the waterline, held by two steel guide pilings with sliding roller hoops, with
    white rubber rub-rails and four iron mooring cleats.
  * Hinged aluminum gangway (1.50 m wide, 1.40 m clear between continuous dual handrails at
    0.92 m) links the concrete bank abutment (z = -2.10 m, y = 0.00 m) to the floating dock
    (z = -8.10 m, y = -0.49 m) at a gentle 1:12.24 wheelchair-accessible slope.
  * Gravel trailer lot spans the bank (z = -2.0..+15.0 m) with a 10.6 m wide ramp launch &
    backing apron on the west and eight side-by-side 3.60 x 12.0 m car-and-trailer bays
    (x = -9.2..+19.6 m, z = +1.8..+13.8 m) marked by timber wheel stops and crushed-stone
    divider stripes, plus a grounded steel fee pay post with blank `sign_panel` at the lot's
    +Z entry (x = -9.6, z = +13.6 m).
  * The stone bank either side is solid too, and its toe goes down into the bed (2026-12-24: a player sank to the knee in it, and it hung over the water).
  * Collider (`solid-colonly`): besides that, the concrete ramp (with top apron & rubbing-rail
    kerb), the floating dock, the gangway (with rail guards & bank abutment), and the steel
    pay post.

Run with:  python3 art/build.py kit_boat_ramp
Writes mods/base/models/kit_boat_ramp.glb and art/data/kit_boat_ramp.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel_lot": "#9b968a",
    "gravel_stripe": "#c8c4b8",
    "riprap_stone": "#7d7b74",
    "bank_grass": "#5a6d43",
    "concrete_ramp": "#b8b5ad",
    "concrete_groove": "#8a8780",
    "concrete_dark": "#8e8b84",
    "timber_rub": "#6e5238",
    "dock_plank": "#9b7e5c",
    "dock_frame": "#634c35",
    "pontoon_black": "#24272b",
    "bumper_white": "#e2e0d8",
    "aluminum": "#aeb5bc",
    "galv_steel": "#8f98a0",
    "iron_dark": "#2d3238",
    "pay_post_blue": "#2f536e",
    "safety_yellow": "#dfb128",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("aluminum", "galv_steel", "bumper_white")
    m = {k: oc.mat(k, v, rough=0.38 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("kit_boat_ramp")
    b.first = m["concrete_ramp"]

    # =========================================================================
    # 1. GRAVEL LOT FOR 8 CAR-AND-TRAILER RIGS (12 m BAYS) & RIPRAP BANK SLOPE
    # =========================================================================
    # Main compacted gravel lot surface flush on bank grade (X: -19.8..+19.8, Z: -2.0..+15.0)
    b.box((0.0, -0.02, 6.50), (39.60, 0.08, 17.00), m["gravel_lot"])
    # Narrow grass verge strip along the bank crest behind the 8 bays (z = -2.0..+1.5, x = -9.2..+19.8)
    b.box((5.30, 0.022, -0.25), (29.00, 0.044, 3.50), m["bank_grass"])

    # Riprap limestone bank armour descending from bank crest (z = -2.0, y = 0.0) into river (z = -9.0, y = -1.35)
    # East shoreline beside dock/gangway (x = -9.95..+19.80)
    rip_e = [(-9.95, -2.00), (19.80, -2.00), (19.80, -9.00), (-9.95, -9.00)]
    b.slab(rip_e, -3.40, 0.02, m["riprap_stone"], solid=True,
           bottom_y=[-1.60, -1.60, -3.40, -3.40],
           top_y=[0.02, 0.02, -1.35, -1.35])
    # West shoreline flanking the boat ramp (x = -19.80..-17.05)
    rip_w = [(-19.80, -2.00), (-17.05, -2.00), (-17.05, -9.00), (-19.80, -9.00)]
    b.slab(rip_w, -3.40, 0.02, m["riprap_stone"], solid=True,
           bottom_y=[-1.60, -1.60, -3.40, -3.40],
           top_y=[0.02, 0.02, -1.35, -1.35])

    # Eight side-by-side 3.60 x 12.0 m car-and-trailer bays (x = -9.20..+19.60, z = +1.80..+13.80)
    BAY_X0 = -9.20
    BAY_W = 3.60
    for i in range(9):
        sx = BAY_X0 + i * BAY_W
        # Pale crushed-stone bay divider stripe (12.0 m long, >= 3.5 cm thick)
        b.box((sx, 0.024, 7.80), (0.14, 0.036, 12.00), m["gravel_stripe"])
    for i in range(8):
        bx = BAY_X0 + (i + 0.5) * BAY_W
        # Treated-timber wheel stop at front (-Z) head of each 12 m bay (z = +1.80)
        b.box((bx, 0.10, 1.80), (2.70, 0.18, 0.20), m["timber_rub"])
        # Short timber marker post at head of bay
        b.box((bx, 0.42, 1.45), (0.12, 0.84, 0.12), m["timber_rub"])

    # =========================================================================
    # 2. GROOVED CONCRETE BOAT RAMP (5.0 m WIDE, EXACT 1:7 SLOPE, 6.65 m UNDER WATER)
    # =========================================================================
    # Centered at x = -14.50 m (spans x = -17.00..-12.00 m -> exact 5.00 m wide)
    RX0, RX1 = -17.00, -12.00
    RCX = -14.50
    Z_TOP = -2.00      # bank crest (y = 0.00 m)
    Z_TOE = -14.60     # submerged toe (12.60 m run at 1:7 -> y = -1.80 m)
    Y_TOE = -(Z_TOP - Z_TOE) / 7.0   # exact -1.80 m (1:7 slope = 8.13 deg)

    def ramp_y(z):
        """Exact height of ramp top surface along Z (0.00 at z = -2.0, -1.80 at z = -14.6)."""
        return -(Z_TOP - z) / 7.0

    # Level concrete top transition apron flush with gravel lot (z = -2.00..+0.80, y = -0.30..+0.025, solid=True)
    b.box((RCX, -0.14, -0.60), (5.00, 0.33, 2.80), m["concrete_ramp"], solid=True)

    # Sloped concrete ramp slab (`solid=True`, smooth walkable & drivable into water)
    ramp_pts = [(RX0, Z_TOP), (RX1, Z_TOP), (RX1, Z_TOE), (RX0, Z_TOE)]
    b.slab(ramp_pts, Y_TOE - 0.35, 0.025, m["concrete_ramp"], solid=True,
           bottom_y=[-0.35, -0.35, Y_TOE - 0.35, Y_TOE - 0.35],
           top_y=[0.025, 0.025, Y_TOE, Y_TOE])

    # Transverse traction grooves across the 5.0 m concrete ramp (20 dark concrete ribs spaced 0.60 m)
    for k in range(20):
        gz = Z_TOP - 0.35 - k * 0.62
        gy = ramp_y(gz)
        b.beam((RX0 + 0.14, gy + 0.015, gz), (RX1 - 0.14, gy + 0.015, gz),
               0.08, 0.036, m["concrete_groove"])

    # Low rubbing rail along the ramp's outer west edge (x = -17.10) + low guide kerb on east edge (x = -11.92)
    # West concrete edge kerb + heavy timber rubbing rail mounted on top (`solid=True`)
    wkerb_pts = [(RX0 - 0.24, Z_TOP), (RX0, Z_TOP), (RX0, Z_TOE), (RX0 - 0.24, Z_TOE)]
    b.slab(wkerb_pts, Y_TOE - 0.30, 0.24, m["concrete_dark"], solid=True,
           bottom_y=[-0.30, -0.30, Y_TOE - 0.30, Y_TOE - 0.30],
           top_y=[0.22, 0.22, Y_TOE + 0.22, Y_TOE + 0.22])
    # Timber rubbing rail beam running along the west edge facing the ramp (`solid=True`)
    b.beam((RX0 - 0.06, 0.28, Z_TOP), (RX0 - 0.06, Y_TOE + 0.28, Z_TOE),
           0.16, 0.16, m["timber_rub"], solid=True)
    # Short galvanized steel support brackets under west rubbing rail
    for gz in (-2.4, -5.2, -8.0, -10.8, -13.6):
        gy = ramp_y(gz)
        b.box((RX0 - 0.12, gy + 0.22, gz), (0.20, 0.18, 0.14), m["galv_steel"])
    # Low east concrete guide kerb separating ramp from floating dock (`solid=True`)
    ekerb_pts = [(RX1, Z_TOP), (RX1 + 0.16, Z_TOP), (RX1 + 0.16, Z_TOE), (RX1, Z_TOE)]
    b.slab(ekerb_pts, Y_TOE - 0.30, 0.16, m["concrete_dark"], solid=True,
           bottom_y=[-0.30, -0.30, Y_TOE - 0.30, Y_TOE - 0.30],
           top_y=[0.14, 0.14, Y_TOE + 0.14, Y_TOE + 0.14])

    # =========================================================================
    # 3. FLOATING DOCK (1.80 m WIDE) BESIDE THE RAMP (WATERLINE y = -0.85 m)
    # =========================================================================
    # Positioned 15 cm east of the ramp's east kerb: x = -11.70..-9.90 m (exact 1.80 m wide!)
    DX0, DX1 = -11.70, -9.90
    DCX = (DX0 + DX1) / 2.0        # -10.80 m
    DZ_NEAR, DZ_FAR = -8.10, -14.50  # 6.40 m long along water
    DCZ = (DZ_NEAR + DZ_FAR) / 2.0   # -11.30 m
    DOCK_TOP = -0.49                 # 0.36 m freeboard above -0.85 m waterline

    # Timber plank deck (1.80 x 0.08 x 6.40 m, walkable solid=True)
    b.box((DCX, DOCK_TOP - 0.04, DCZ), (1.80, 0.08, 6.40), m["dock_plank"], solid=True)
    # Timber perimeter frame stringers beneath deck (y = -0.65..-0.53 m)
    for sx in (DX0 + 0.07, DX1 - 0.07):
        b.box((sx, DOCK_TOP - 0.14, DCZ), (0.12, 0.12, 6.40), m["dock_frame"])
    for sz in (DZ_NEAR - 0.07, DZ_FAR + 0.07):
        b.box((DCX, DOCK_TOP - 0.14, sz), (1.80, 0.12, 0.12), m["dock_frame"])
    # Plank seam relief strips seated nearly flush in the dock top (3.2 cm thick, 4 mm proud)
    for k in range(7):
        pz = DZ_FAR + 0.45 + k * 0.90
        b.box((DCX, DOCK_TOP - 0.012, pz), (1.76, 0.032, 0.04), m["dock_frame"])
    # Six black rotomolded HDPE pontoon float drums beneath deck (y = -0.95..-0.61 m)
    for fx in (DX0 + 0.36, DX1 - 0.36):
        for fz in (-9.25, -11.30, -13.35):
            b.box((fx, -0.78, fz), (0.56, 0.34, 1.72), m["pontoon_black"], solid=True)
    # Continuous white rubber rub-rail bumper along the boat/ramp side (west edge) & end
    b.box((DX0 - 0.04, DOCK_TOP - 0.06, DCZ), (0.08, 0.12, 6.44), m["bumper_white"])
    b.box((DCX, DOCK_TOP - 0.06, DZ_FAR - 0.04), (1.84, 0.12, 0.08), m["bumper_white"])
    # Four dark-iron boat mooring cleats along the dock edges (clear of east guide pilings at -9.0/-13.6)
    for cx, cz in ((DX0 + 0.14, -9.20), (DX0 + 0.14, -13.40), (DX1 - 0.14, -10.30), (DX1 - 0.14, -12.30)):
        b.box((cx, DOCK_TOP + 0.03, cz), (0.10, 0.05, 0.24), m["iron_dark"])
        b.box((cx, DOCK_TOP + 0.07, cz), (0.08, 0.04, 0.34), m["iron_dark"])
    # Two galvanized steel guide pilings on east edge of floating dock (anchored into riverbed)
    for pz in (-9.00, -13.60):
        b.box((DX1 + 0.20, -0.75, pz), (0.20, 2.70, 0.20), m["galv_steel"], solid=True)
        b.box((DX1 + 0.20, 0.62, pz), (0.24, 0.05, 0.24), m["iron_dark"])
        # Heavy steel guide hoop bolted from dock frame around the piling
        b.box((DX1 + 0.16, DOCK_TOP - 0.08, pz), (0.38, 0.12, 0.36), m["iron_dark"])

    # =========================================================================
    # 4. HINGED GANGWAY WITH DUAL HANDRAILS (BANK ABUTMENT TO FLOATING DOCK)
    # =========================================================================
    # Concrete bank abutment pad flush at y = 0.00 m (z = -2.10..-0.60, solid=True)
    b.box((DCX, -0.20, -1.35), (2.10, 0.44, 1.50), m["concrete_dark"], solid=True)
    # Twin heavy steel hinge pin brackets at z = -2.10 m, y = 0.02 m
    for hx in (DCX - 0.62, DCX + 0.62):
        b.box((hx, 0.04, -2.08), (0.14, 0.12, 0.18), m["iron_dark"])

    # Sloped aluminum gangway deck (1.50 m wide, 6.00 m run from z = -2.10, y = 0.00 to z = -8.10, y = -0.49)
    # Exact 1:12.24 slope (walkable solid=True, 1.40 m clear inside dual handrails!)
    GW = 1.50
    GZ0, GZ1 = -2.10, -8.10
    GY0, GY1 = 0.02, DOCK_TOP + 0.02   # +0.02 down to -0.47 m
    gw_pts = [(DCX - GW / 2.0, GZ0), (DCX + GW / 2.0, GZ0),
              (DCX + GW / 2.0, GZ1), (DCX - GW / 2.0, GZ1)]
    b.slab(gw_pts, GY1 - 0.10, GY0, m["aluminum"], solid=True,
           bottom_y=[GY0 - 0.10, GY0 - 0.10, GY1 - 0.10, GY1 - 0.10],
           top_y=[GY0, GY0, GY1, GY1])
    # Steel transition roller flap resting cleanly onto the floating dock end
    b.box((DCX, DOCK_TOP + 0.025, GZ1 - 0.18), (1.46, 0.04, 0.40), m["galv_steel"], solid=True)

    # Continuous aluminum handrails on BOTH sides of the gangway (0.92 m top rail, 0.48 m mid rail)
    for side in (-1, 1):
        rx = DCX + side * (GW / 2.0 - 0.04)
        # Top handrail (solid=True guard rail) & mid rail
        b.beam((rx, GY0 + 0.92, GZ0), (rx, GY1 + 0.92, GZ1), 0.055, 0.055, m["aluminum"], solid=True)
        b.beam((rx, GY0 + 0.48, GZ0), (rx, GY1 + 0.48, GZ1), 0.045, 0.045, m["aluminum"])
        # Side aluminum truss toe-curb beam
        b.beam((rx, GY0 + 0.06, GZ0), (rx, GY1 + 0.06, GZ1), 0.055, 0.12, m["galv_steel"])
        # Five vertical stanchions per side spaced 1.50 m
        for k in range(5):
            t = k / 4.0
            sz = GZ0 + (GZ1 - GZ0) * t
            sy = GY0 + (GY1 - GY0) * t
            b.box((rx, sy + 0.46, sz), (0.055, 0.94, 0.055), m["aluminum"], solid=True)

    # =========================================================================
    # 5. STEEL PAY POST AT THE LOT'S ENTRY (+Z, x = -9.60, z = +13.60 m)
    # =========================================================================
    PX, PZ = -9.60, 13.60
    # Concrete footing collar (solid=True)
    b.box((PX, 0.07, PZ), (0.64, 0.14, 0.64), m["concrete_dark"], solid=True)
    # Heavy painted steel box post (y = 0.00..2.18 m, solid=True)
    b.box((PX, 1.12, PZ), (0.16, 2.12, 0.16), m["pay_post_blue"], solid=True)
    # Welded steel fee collection vault box & envelope chute mounted on post (+Z side)
    b.box((PX, 1.04, PZ + 0.16), (0.34, 0.50, 0.24), m["pay_post_blue"], solid=True)
    b.box((PX, 1.24, PZ + 0.28), (0.28, 0.06, 0.08), m["safety_yellow"])   # fee deposit slot lip
    b.box((PX, 0.92, PZ + 0.28), (0.14, 0.16, 0.05), m["galv_steel"])      # lock plate
    # Sloped steel rain hood over fee box
    b.beam((PX, 1.33, PZ + 0.06), (PX, 1.29, PZ + 0.32), 0.40, 0.045, m["iron_dark"])
    # Blank municipal fee/rules `sign_panel` mounted cleanly above the fee box facing +Z entry
    b.box((PX, 1.82, PZ + 0.10), (0.66, 0.78, 0.06), m["iron_dark"], solid=True)
    b.box((PX, 1.82, PZ + 0.14), (0.58, 0.68, 0.04), m["sign_panel"])

    notes = (
        "Riverside park boat ramp (`kit_boat_ramp`, 40 x 30 m, -Z water, +Z park road entry, "
        "origin at bank/lot grade y = 0.00 m, nominal waterline y = -0.85 m): 5.00 m wide grooved "
        "concrete boat ramp (x = -17.0..-12.0 m) sloping at exact 1 in 7 (8.13 deg) from bank crest "
        "(z = -2.0 m, y = 0.0 m) to z = -14.6 m (y = -1.80 m, running 6.65 m under the -0.85 m "
        "waterline) with 20 traction grooves, west timber-and-steel rubbing rail, and east guide kerb. "
        "Beside it sits a 1.80 x 6.40 m floating timber dock on six black HDPE pontoons (deck y = -0.49 m) "
        "held by two steel guide pilings, joined to a concrete bank abutment by a 6.0 m hinged aluminum "
        "gangway (1:12.24 slope, 1.40 m clear inside continuous dual handrails). Bank gravel lot holds a "
        "west launch/backing court, eight 3.6 x 12.0 m car-and-trailer bays with timber wheel stops, "
        "and a grounded steel fee pay post with blank `sign_panel` at the +Z lot entry. `solid-colonly` "
        "covers the ramp, floating dock, gangway, and pay post."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
