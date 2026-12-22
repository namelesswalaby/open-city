"""Oxgate newer 615 m river bridge: repeating plumb concrete river and approach pier bent.

Measured in game axes (bridge runs along X, +Y up, -Z upstream north, +Z downstream south):
  * Zero (0, 0, 0) sits at river water datum (y = 0.00 m):
      - Bearing cap top sits strictly at y = +9.00 m, matching the 2.00 m steel plate girders under
        the 11.00 m roadway to give an exact 9.00 m towboat navigation clearance.
      - Twenty stand on z 4750, one at each joint between spans: x -1360, -1330, -1300, -1270, then the
        crest's -1240, -1220, -1200, -1170, -1140, -1110, -1080, -1050, -1020, -990 and -960 at the water's
        level, then -930, -900, -870, -840 and -810. An approach pier is lowered 0.04 m for each metre
        past the crest's end.
      - Deep foundation plinth extends to y = -5.00 m so channel piers ground in the riverbed and
        lowered approach piers bury cleanly into the 1-in-25 approach banks while remaining plumb.
  * Asymmetric structural design matching the 14.50 m asymmetric deck:
      - Twin heavy concrete columns stand under the north two-lane lorry carriageway (z = -4.90 m
        and +0.50 m), tied by a mid-height web strut.
      - At y = +7.45 .. +9.00 m, the concrete hammerhead cap beam cantilevers asymmetrically south
        to z = +5.85 m on a tapered corbel haunch to carry the south walk-and-cycle girder.
      - Six elastomeric bearing pads at z = -5.10, -0.20, and +4.90 m seat adjacent spans.
      - Water-level barge fender plinth (y = -5.00 .. +2.10 m) with dark wet staining, pointed
        upstream (-Z) ice-breaker cutwater nose, timber barge rubbing strakes, and towboat
        navigation marker panels. Solid collider: solid-colonly.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9c988f",
    "concrete_dark": "#7a766e",
    "concrete_wet": "#5c5952",
    "timber_fender": "#624a33",
    "steel_dark": "#2c373f",
    "bearing_black": "#232629",
    "nav_amber": "#d89e2c",
    "nav_white": "#e5e1d6",
}

FOOT_Y = -5.00
PLINTH_TOP = 2.10
CAP_TOP = 9.00


def build():
    oc.reset()
    m = {
        role: oc.mat(role, col, rough=0.36 if "nav" in role else (0.50 if "steel" in role or "bearing" in role else 0.88))
        for role, col in COLOURS.items()
    }
    b = Build("oxgate_newer_bridge_pier")
    b.first = m["concrete"]

    # --- 1. Submerged & Waterline Barge Fender Wall (y = -5.00 .. +2.10 m, z = -6.00 .. +3.20 m) ---
    # Submerged wet base (y = -5.00 .. +0.45 m) & dry upper fender plinth (+0.45 .. +2.10 m)
    b.box((0.0, (-5.00 + 0.45) / 2.0, -1.40), (2.70, 5.45, 9.20), m["concrete_wet"], solid=True)
    b.box((0.0, (0.45 + PLINTH_TOP) / 2.0, -1.40), (2.60, PLINTH_TOP - 0.45, 9.10), m["concrete_dark"], solid=True)
    b.box((0.0, PLINTH_TOP + 0.10, -1.40), (2.76, 0.20, 9.30), m["concrete"], solid=True)

    # Pointed upstream (-Z north) ice-breaker and driftwood cutwater nose
    cut_wet = [(-1.35, -6.00), (0.0, -8.15), (1.35, -6.00)]
    b.slab(cut_wet, FOOT_Y, 0.45, m["concrete_wet"], solid=True)
    cut_dry = [(-1.30, -5.95), (0.0, -8.05), (1.30, -5.95)]
    b.slab(cut_dry, 0.45, PLINTH_TOP + 0.18, m["concrete_dark"], solid=True)
    # Steel armor angle plate along the upstream cutwater prow edge
    b.beam((0.0, -0.40, -8.10), (0.0, PLINTH_TOP + 0.15, -8.05), 0.18, 0.18, m["steel_dark"])

    # Chamfered downstream (+Z south) tail nose on the fender plinth
    tail_pts = [(1.30, 3.15), (0.72, 4.25), (-0.72, 4.25), (-1.30, 3.15)]
    b.slab(tail_pts, FOOT_Y, 0.45, m["concrete_wet"], solid=True)
    b.slab(tail_pts, 0.45, PLINTH_TOP + 0.18, m["concrete_dark"], solid=True)

    # Heavy horizontal timber barge-rubbing strakes bolted to east & west channel faces of plinth
    for sx in (-1.36, 1.36):
        for fy in (0.75, 1.45):
            b.box((sx, fy, -1.40), (0.14, 0.22, 8.40), m["timber_fender"])

    # --- 2. Twin Main Concrete Columns Under the North Two-Lane Carriageway (z = -4.90, +0.50 m) ---
    col_bot = PLINTH_TOP + 0.20   # 2.30 m
    col_top = 7.55
    for cz in (-4.90, 0.50):
        b.box((0.0, (col_bot + col_top) / 2.0, cz), (1.95, col_top - col_bot, 2.15), m["concrete"], solid=True)
    # Mid-height concrete shear tie beam between the two roadway columns
    b.box((0.0, 5.10, -2.20), (1.20, 0.95, 3.40), m["concrete_dark"], solid=True)

    # --- 3. Asymmetric Hammerhead Cap Beam & South Cycle-Path Cantilever (y = 7.55 .. 9.00 m) ---
    # Main cap beam spanning roadway girders (z = -6.05 .. +1.65 m)
    b.box((0.0, 8.275, -2.20), (2.25, 1.45, 7.70), m["concrete"], solid=True)
    # Tapered concrete cantilever bracket reaching south (z = +1.55 .. +5.90 m) to support cycle girder!
    cant_outline = [(-1.05, 5.90), (1.05, 5.90), (1.05, 1.55), (-1.05, 1.55)]
    b.slab(
        cant_outline, 0.0, 0.0, m["concrete"], solid=True,
        top_y=[8.92, 8.92, 8.92, 8.92],
        bottom_y=[8.05, 8.05, 7.20, 7.20],
    )
    # Continuous upper cap coping slab strictly topping out at y = 8.92 m (+ 0.08 m bearings = 9.00 m!)
    b.box((0.0, 8.84, -0.08), (2.34, 0.16, 12.10), m["concrete"], solid=True)

    # Six elastomeric girder bearing shoes (paired at x = -0.58 and +0.58 m for incoming and outgoing spans)
    for gz in (-5.10, -0.20, 4.90):
        for bx in (-0.58, 0.58):
            b.box((bx, 8.95, gz), (0.58, 0.06, 0.82), m["concrete_dark"], solid=True)
            b.box((bx, 8.99, gz), (0.46, 0.03, 0.66), m["bearing_black"])

    # --- 4. Towboat Navigation Clearance Marker Board & Inspection Ladder Rungs ---
    # Channel navigation clearance marker on east and west faces (amber centre panel)
    for sx in (-1.19, 1.19):
        b.box((sx, 8.25, -2.20), (0.05, 0.72, 0.72), m["nav_white"])
        b.box((sx, 8.25, -2.20), (0.07, 0.46, 0.46), m["nav_amber"])
    # Asymmetric steel maintenance inspection rungs up the south face of the south column (+Z at z = +1.62)
    for k in range(8):
        ry = 2.65 + k * 0.62
        b.box((0.0, ry, 1.62), (0.44, 0.045, 0.12), m["steel_dark"])

    notes = (
        "Repeating plumb concrete river and approach pier bent for the 615.0 m newer river bridge "
        "(water datum at y = 0.00 m, bearing pads strictly at y = +9.00 m for 9.00 m towboat "
        "clearance, riverbed footing to y = -5.00 m). Twenty stand at the span joints, x -1360 to -810 on "
        "z 4750. Twin heavy concrete columns under the north "
        "roadway (z = -4.90 and +0.50 m) support an asymmetric hammerhead cap beam cantilevering "
        "south to z = +5.90 m under the 3.00 m walk-and-cycle girder. Waterline barge fender "
        "plinth features wet staining, armored upstream (-Z) cutwater prow, timber rubbing "
        "strakes, navigation marker panels, and south inspection rungs. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_newer_bridge_pier", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_newer_bridge_pier",
        (16.0, 14.5, 14.8),
        shots=(("front", 38, 16), ("back", 218, 16)),
        middle=bl((0.0, 2.0, -0.6)),
    )


if __name__ == "__main__":
    build()
