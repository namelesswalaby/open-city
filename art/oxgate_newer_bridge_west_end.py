"""Oxgate newer 615 m river bridge: 7.50 m west town-side land abutment.

Measured in game axes (+X east onto the bridge, -X west onto land, +Y up, +Z south):
  * Part of the 615.0 m crossing (7.50 m west abutment + eighteen 30.00 m and three 20.00 m spans +
    7.50 m east abutment = 615.0 m; art/oxgate_newer_bridge_span.py lists them). Zero (0, 0, 0) sits
    on the roadway crown at the piece's middle.
  * Stands from x -1397.5 to -1390 on z 4750, tipped 1 in 25 with the approach: its road is at
    4.70 m at the land end and 5.00 m at the bridge end.
  * Matches the exact 14.50 m asymmetric cross-section (z = -7.25 .. +7.25 m):
      - z = -7.25 .. -6.75 m (0.50 m): north concrete and steel bridge parapet.
      - z = -6.75 .. +3.25 m (10.00 m): two 3.50 m lanes (centre at z = -1.75 m) flanked by
        two 1.50 m paved shoulders.
      - z = +3.25 .. +3.75 m (0.50 m): concrete traffic separator barrier.
      - z = +3.75 .. +6.75 m (3.00 m): green-surfaced shared walk and cycle path.
      - z = +6.75 .. +7.25 m (0.50 m): south outer cyclist-height parapet rail.
  * West town-side abutment structure:
      - East face (x = +3.75 m) carries a stepped concrete bearing shelf at y = -2.00 m with three
        elastomeric bearing plinths to seat the first 30.0 m steel girder span, plus a steel tooth
        expansion joint across the deck.
      - Deep concrete abutment breast wall reaching to y = -6.50 m, flared west retaining wing
        walls, an electrical lighting switch cabinet on the north wing, and a path threshold apron
        on the south side. Solid collider: solid-colonly.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "asphalt": "#48494c",
    "shoulder": "#5a5b5e",
    "path_green": "#216856",
    "stripe_yellow": "#d2a83c",
    "stripe_white": "#dedbd2",
    "concrete": "#9d9990",
    "concrete_dark": "#7a766e",
    "steel_slate": "#41525c",
    "rail_dark": "#262b2e",
    "reflector": "#d98e2b",
}

LX = 7.50
HX = LX / 2.0        # 3.75 m
FOOT_Y = -6.50


def build():
    oc.reset()
    m = {
        role: oc.mat(role, col, rough=0.35 if role == "reflector" else (0.48 if "steel" in role or "rail" in role else 0.88))
        for role, col in COLOURS.items()
    }
    b = Build("oxgate_newer_bridge_west_end")
    b.first = m["concrete"]

    # --- 1. Main Concrete Abutment Breast Block & Bearing Seat Shelf (y = -6.50 .. -0.24 m) ---
    # West land half (x = -3.75 .. +2.55 m) rises full height to deck underside (-0.24 m)
    b.box((-0.60, (FOOT_Y - 0.24) / 2.0, 0.0), (6.30, -0.24 - FOOT_Y, 14.50), m["concrete_dark"], solid=True)
    # East bridge-seat ledge (x = +2.55 .. +3.75 m) steps down to y = -2.15 m to seat 2.00 m girders!
    b.box((3.15, (FOOT_Y - 2.15) / 2.0, 0.0), (1.20, -2.15 - FOOT_Y, 14.50), m["concrete_dark"], solid=True)
    # Three concrete bearing pedestals on shelf at z = -5.10, -0.20, +4.90 m (top y = -2.00 m)
    for bz in (-5.10, -0.20, 4.90):
        b.box((3.20, -2.075, bz), (0.86, 0.15, 1.15), m["concrete"], solid=True)
        b.box((3.20, -1.98, bz), (0.64, 0.05, 0.84), m["rail_dark"])
    # Backwall behind girder ends (x = +2.35 .. +2.65 m, y = -2.15 .. -0.24 m)
    b.box((2.50, -1.195, 0.0), (0.30, 1.91, 14.46), m["concrete"], solid=True)

    # The first span's girders carry on over the bearings: their ends, drawn here (the span is only as long as its deck)
    for gz in (-5.10, -0.20, 4.90):
        b.box((3.17, -1.12, gz), (1.04, 1.76, 0.22), m["steel_slate"], solid=True)
        b.box((3.17, -1.93, gz), (1.04, 0.14, 0.58), m["rail_dark"])
        b.box((3.17, -0.30, gz), (1.04, 0.12, 0.52), m["rail_dark"])

    # --- 2. Asymmetric 14.50 m Deck Surfaces (y = 0.00 m) ---
    # Concrete deck structural sub-slab (x = -3.75 .. +3.75 m, y = -0.24 .. -0.02 m)
    b.box((0.0, -0.13, 0.0), (LX, 0.22, 14.50), m["concrete"], solid=True)

    # North shoulder (z = -6.75 .. -5.25 m, 1.50 m), Two 3.50 m lanes (-5.25 .. +1.75 m), South shoulder (+1.75 .. +3.25 m)
    b.box((0.0, -0.01, -6.00), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, -0.01, -1.75), (LX, 0.04, 7.00), m["asphalt"], solid=True)
    b.box((0.0, -0.01, 2.50), (LX, 0.04, 1.50), m["shoulder"], solid=True)

    # Green walk-and-cycle path on south side (z = +3.75 .. +6.75 m, 3.00 m wide)
    b.box((0.0, 0.00, 5.25), (LX, 0.05, 3.00), m["path_green"], solid=True)

    # Lane markings: double yellow at z = -1.75 m, white fog lines at -5.25 and +1.75 m, dashed cycle line at +5.25 m
    for dz in (-0.12, 0.12):
        b.box((0.0, 0.016, -1.75 + dz), (LX - 0.18, 0.015, 0.10), m["stripe_yellow"])
    for wz in (-5.22, 1.72):
        b.box((0.0, 0.016, wz), (LX - 0.18, 0.015, 0.10), m["stripe_white"])
    for cx in (-2.40, 0.0, 2.40):
        b.box((cx, 0.028, 5.25), (1.30, 0.015, 0.08), m["stripe_white"])

    # Steel expansion tooth joint across east bridge edge (x = +3.66 m)
    b.box((3.66, 0.015, -1.75), (0.18, 0.02, 10.00), m["steel_slate"])
    b.box((3.66, 0.030, 5.25), (0.18, 0.02, 3.00), m["steel_slate"])

    # --- 3. Parapets & Traffic-to-Cycle Separator Barrier (matching 30 m span ends!) ---
    # North outer parapet (z = -7.25 .. -6.75 m): 0.84 m concrete wall + steel top rail at 1.14 m
    b.box((0.0, 0.42, -7.00), (LX, 0.84, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.11, -7.00), (LX, 0.07, 0.10), m["rail_dark"], solid=True)
    for px in (-2.80, 0.0, 2.80):
        b.box((px, 0.96, -7.00), (0.09, 0.24, 0.09), m["rail_dark"])

    # Middle traffic-to-path separator barrier (z = +3.25 .. +3.75 m, 0.92 m high) + west nose reflector!
    b.box((0.20, 0.46, 3.50), (LX - 0.40, 0.92, 0.50), m["concrete"], solid=True)
    # Tapered crash-cushion nose at west entry (-3.65 .. -3.35 m) with amber hazard reflector
    b.box((-3.50, 0.34, 3.50), (0.34, 0.68, 0.44), m["concrete_dark"], solid=True)
    b.box((-3.68, 0.48, 3.50), (0.04, 0.26, 0.26), m["reflector"])

    # South outer walk-and-cycle parapet (z = +6.75 .. +7.25 m): 0.58 m concrete wall + 1.28 m cyclist rail
    b.box((0.0, 0.29, 7.00), (LX, 0.58, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.25, 7.00), (LX, 0.065, 0.09), m["rail_dark"], solid=True)
    b.box((0.0, 0.92, 7.00), (LX, 0.05, 0.06), m["steel_slate"])
    for px in (-2.80, 0.0, 2.80):
        b.box((px, 0.91, 7.00), (0.08, 0.68, 0.08), m["rail_dark"])

    # --- 4. Distinct Town-Side Flared Retaining Wing Walls & Electrical Feeder Cabinet ---
    # North flared concrete wing wall & bridge lighting feeder switch cabinet (only on west end!)
    north_wing = [(-3.75, -7.25), (-0.80, -7.25), (-0.80, -7.95), (-3.75, -9.15)]
    b.slab(north_wing, FOOT_Y, 0.78, m["concrete"], solid=True)
    b.box((-2.85, 1.34, -7.95), (0.92, 1.12, 0.56), m["steel_slate"], solid=True)
    b.box((-2.85, 1.93, -7.95), (1.00, 0.06, 0.64), m["rail_dark"])

    # South shorter retaining wing wall beside the town cycle-path entrance
    south_wing = [(-3.75, 9.05), (-1.10, 7.80), (-1.10, 7.25), (-3.75, 7.25)]
    b.slab(south_wing, FOOT_Y, 0.56, m["concrete"], solid=True)

    notes = (
        "West town-side land abutment of the 615.0 m newer river bridge (7.50 m along X, 14.50 m "
        "deck width, roadway top at y = 0.00 m, footing to y = -6.50 m). Stands "
        "at x -1397.5 to -1390, tipped 1 in 25 with the approach. Carries the asymmetric "
        "10.00 m two-lane roadway with 1.50 m shoulders on the north (-Z), 0.50 m concrete "
        "separator barrier with west amber hazard nose, and 3.00 m green walk-and-cycle path on "
        "the south (+Z). Stepped east girder bearing shelf at y = -2.00 m with elastomeric pads, "
        "flared concrete wing walls, and north lighting feeder cabinet. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_newer_bridge_west_end", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_newer_bridge_west_end",
        (20.0, 12.0, 9.5),
        shots=(("front", 38, 20), ("back", 218, 20)),
        middle=bl((0.0, -2.3, 0.0)),
    )


if __name__ == "__main__":
    build()
