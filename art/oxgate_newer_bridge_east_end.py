"""Oxgate newer 615 m river bridge: 7.50 m east highway-side land abutment (unmirrored).

Measured in game axes (-X west toward the bridge spans, +X east onto land, +Y up, +Z south):
  * Completes the 615.0 m crossing (7.50 m west abutment + eighteen 30.00 m and three 20.00 m spans +
    7.50 m east abutment = 615.0 m; art/oxgate_newer_bridge_span.py lists them). Zero (0, 0, 0) sits
    on the roadway crown at the piece's middle.
  * Stands from x -790 to -782.5 on z 4750, level, its road at 4.20 m: the land's own height there.
  * Preserves the exact 14.50 m asymmetric cross-section without mirroring:
      - North parapet (-7.25 .. -6.75 m), 10.00 m two-lane carriageway and shoulders (-6.75 ..
        +3.25 m), 0.50 m concrete separator barrier (+3.25 .. +3.75 m) with east amber hazard
        nose, 3.00 m south green walk-and-cycle path (+3.75 .. +6.75 m), and south tall cyclist
        parapet (+6.75 .. +7.25 m).
  * Distinct east rural-side engineering (not mirrored from the west town abutment):
      - West face (x = -3.75 m) carries the stepped y = -2.00 m girder bearing shelf with three
        elastomeric bearing pedestals and steel expansion joint to receive the easternmost span.
      - East embankment features stepped concrete wing walls, sloped quarry-stone riprap erosion
        aprons, a concrete storm-water drainage flume chute down the south bank, and a highway
        bridge marker post on the northeast shoulder. Solid collider: solid-colonly.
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
    "riprap_stone": "#726e65",
    "steel_slate": "#41525c",
    "rail_dark": "#262b2e",
    "reflector": "#d98e2b",
    "sign_panel": "#eae5d7",
}

LX = 7.50
FOOT_Y = -6.50


def build():
    oc.reset()
    m = {
        role: oc.mat(role, col, rough=0.35 if role == "reflector" else (0.48 if "steel" in role or "rail" in role else 0.88))
        for role, col in COLOURS.items()
    }
    b = Build("oxgate_newer_bridge_east_end")
    b.first = m["concrete"]

    # --- 1. Concrete Breast Block & West Girder Bearing Shelf (y = -6.50 .. -0.24 m) ---
    # East land half (x = -2.55 .. +3.75 m) rises full height to deck underside (-0.24 m)
    b.box((0.60, (FOOT_Y - 0.24) / 2.0, 0.0), (6.30, -0.24 - FOOT_Y, 14.50), m["concrete_dark"], solid=True)
    # West bridge-seat shelf (x = -3.75 .. -2.55 m) steps down to y = -2.15 m for incoming 2.00 m girders!
    b.box((-3.15, (FOOT_Y - 2.15) / 2.0, 0.0), (1.20, -2.15 - FOOT_Y, 14.50), m["concrete_dark"], solid=True)
    for bz in (-5.10, -0.20, 4.90):
        b.box((-3.20, -2.075, bz), (0.86, 0.15, 1.15), m["concrete"], solid=True)
        b.box((-3.20, -1.98, bz), (0.64, 0.05, 0.84), m["rail_dark"])
    # Backwall behind girder ends (x = -2.65 .. -2.35 m)
    b.box((-2.50, -1.195, 0.0), (0.30, 1.91, 14.46), m["concrete"], solid=True)

    # The first span's girders carry on over the bearings: their ends, drawn here (the span is only as long as its deck)
    for gz in (-5.10, -0.20, 4.90):
        b.box((-3.17, -1.12, gz), (1.04, 1.76, 0.22), m["steel_slate"], solid=True)
        b.box((-3.17, -1.93, gz), (1.04, 0.14, 0.58), m["rail_dark"])
        b.box((-3.17, -0.30, gz), (1.04, 0.12, 0.52), m["rail_dark"])

    # --- 2. Unmirrored 14.50 m Deck Surfaces (North Roadway, South Green Walk-and-Cycle Path) ---
    b.box((0.0, -0.13, 0.0), (LX, 0.22, 14.50), m["concrete"], solid=True)
    b.box((0.0, -0.01, -6.00), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, -0.01, -1.75), (LX, 0.04, 7.00), m["asphalt"], solid=True)
    b.box((0.0, -0.01, 2.50), (LX, 0.04, 1.50), m["shoulder"], solid=True)
    b.box((0.0, 0.00, 5.25), (LX, 0.05, 3.00), m["path_green"], solid=True)

    for dz in (-0.12, 0.12):
        b.box((0.0, 0.016, -1.75 + dz), (LX - 0.18, 0.015, 0.10), m["stripe_yellow"])
    for wz in (-5.22, 1.72):
        b.box((0.0, 0.016, wz), (LX - 0.18, 0.015, 0.10), m["stripe_white"])
    for cx in (-2.40, 0.0, 2.40):
        b.box((cx, 0.028, 5.25), (1.30, 0.015, 0.08), m["stripe_white"])

    # Steel expansion tooth joint across west bridge edge (x = -3.66 m)
    b.box((-3.66, 0.015, -1.75), (0.18, 0.02, 10.00), m["steel_slate"])
    b.box((-3.66, 0.030, 5.25), (0.18, 0.02, 3.00), m["steel_slate"])

    # --- 3. Parapets & Middle Separator Barrier with East Hazard Nose ---
    b.box((0.0, 0.42, -7.00), (LX, 0.84, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.11, -7.00), (LX, 0.07, 0.10), m["rail_dark"], solid=True)
    for px in (-2.80, 0.0, 2.80):
        b.box((px, 0.96, -7.00), (0.09, 0.24, 0.09), m["rail_dark"])

    b.box((-0.20, 0.46, 3.50), (LX - 0.40, 0.92, 0.50), m["concrete"], solid=True)
    b.box((3.50, 0.34, 3.50), (0.34, 0.68, 0.44), m["concrete_dark"], solid=True)
    b.box((3.68, 0.48, 3.50), (0.04, 0.26, 0.26), m["reflector"])

    b.box((0.0, 0.29, 7.00), (LX, 0.58, 0.50), m["concrete"], solid=True)
    b.box((0.0, 1.25, 7.00), (LX, 0.065, 0.09), m["rail_dark"], solid=True)
    b.box((0.0, 0.92, 7.00), (LX, 0.05, 0.06), m["steel_slate"])
    for px in (-2.80, 0.0, 2.80):
        b.box((px, 0.91, 7.00), (0.08, 0.68, 0.08), m["rail_dark"])

    # --- 4. Distinct Rural-Side Stepped Wing Walls, Riprap Toe Aprons & South Drainage Flume ---
    # Stepped north concrete wing wall + sloped quarry-stone riprap revetment apron
    n_wing = [(0.50, -7.25), (3.75, -7.25), (3.75, -8.85), (0.50, -7.85)]
    b.slab(n_wing, FOOT_Y, 0.42, m["concrete"], solid=True)
    n_rip = [(-0.80, -7.25), (3.75, -8.85), (3.75, -10.05), (-0.80, -8.40)]
    b.slab(
        n_rip, 0.0, 0.0, m["riprap_stone"], solid=True,
        top_y=[-1.20, -1.60, -3.40, -3.00],
        bottom_y=[FOOT_Y, FOOT_Y, FOOT_Y, FOOT_Y],
    )
    # Northeast bridge marker post and blank reflectorized identification plate
    b.box((3.40, 1.32, -7.75), (0.11, 1.85, 0.11), m["steel_slate"], solid=True)
    b.box((3.47, 1.85, -7.75), (0.05, 0.56, 0.42), m["sign_panel"])
    b.box((3.49, 1.42, -7.75), (0.04, 0.18, 0.14), m["reflector"])

    # South wing wall with concrete storm-water runoff flume chute & riprap splash pad
    s_wing = [(0.80, 7.80), (3.75, 8.75), (3.75, 7.25), (0.80, 7.25)]
    b.slab(s_wing, FOOT_Y, 0.36, m["concrete"], solid=True)
    # Sloped concrete storm-water flume channel down the south embankment face (x = -0.35 .. +0.75 m)
    flume_pts = [(-0.35, 9.45), (0.75, 9.45), (0.75, 7.25), (-0.35, 7.25)]
    b.slab(
        flume_pts, 0.0, 0.0, m["concrete_dark"], solid=True,
        top_y=[-3.60, -3.60, -0.30, -0.30],
        bottom_y=[FOOT_Y, FOOT_Y, FOOT_Y, FOOT_Y],
    )
    # Flume kerb cheeks directing deck drainage down onto riprap splash pad
    b.beam((-0.30, -0.22, 7.30), (-0.30, -3.50, 9.40), 0.14, 0.24, m["concrete"])
    b.beam((0.70, -0.22, 7.30), (0.70, -3.50, 9.40), 0.14, 0.24, m["concrete"])
    b.box((0.20, -5.00, 9.75), (1.85, 3.00, 1.20), m["riprap_stone"], solid=True)

    notes = (
        "East highway-side land abutment of the 615.0 m newer river bridge (7.50 m along X, "
        "14.50 m deck width, roadway top at y = 0.00 m, footing to y = -6.50 m, unmirrored). "
        "Stands level at x -790 to -782.5, its road at 4.20 m. "
        "Keeps the 10.00 m roadway and shoulders on the north (-Z), 0.50 m separator barrier with "
        "east amber hazard nose, and 3.00 m green walk-and-cycle path continuously on the south "
        "(+Z). West girder bearing shelf at y = -2.00 m with elastomeric pads, stepped rural wing "
        "walls, sloped quarry-stone riprap revetment, south storm-water drainage flume, and "
        "northeast bridge marker post. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_newer_bridge_east_end", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_newer_bridge_east_end",
        (22.5, 13.0, 10.0),
        shots=(("front", 38, 20), ("back", 218, 20)),
        middle=bl((0.0, -2.3, 0.0)),
    )


if __name__ == "__main__":
    build()
