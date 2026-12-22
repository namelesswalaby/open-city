"""Oxgate riverside tall lift shaft: 26.00 m outdoor steel, limestone, and glass hoistway tower.

Measured in game axes (+X east toward bluff, -X west toward river, +Y up, +Z south toward park):
  * Serves the 26.00 m vertical drop between Main Street's south bridge walk (y = 26.00 m) and
    the flat riverside park landing (y = 0.00 m, with foundation pit extending to y = -1.50 m).
  * Clear hoistway cage: 2.60 m wide (x = -1.30 .. +1.30 m) by 2.70 m deep (z = -1.35 .. +1.35 m),
    unobstructed vertically from y = 0.00 m to y = 28.70 m.
  * Walkthrough doorways (1.40 m clear width x 2.30 m clear height, completely open in
    solid-colonly):
      - Lower park landing portal at y = 0.00 m on the south (+Z) face, sheltered by a cantilevered
        oxidized-copper waiting canopy with warm porch lamp and east call-button pedestal.
      - Upper bridge portal at y = 26.00 m on the north (-Z) face, joined to a cantilevered 1.50 m
        bridge-connection gangway deck with steel guardrails.
  * Asymmetric small-town municipal architecture:
      - Coursed limestone base plinth with a west-side (-X) electrical and hydraulic control room
        annex and steel conduit riser up the northwest column.
      - Panoramic river-view glass bays on west (-X) and south (+Z), paired with exposed steel
        guide rails, counterweight channel, and diagonal wind bracing on the east (+X) bluff side.
      - Louvered steel machine penthouse crowned by a pitched oxidized-copper weather hood at
        y = 30.85 m.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#c7bea8",
    "limestone_dark": "#9d9481",
    "concrete": "#98948b",
    "steel": "#394843",
    "steel_dark": "#26302d",
    "stainless": "#bcc4ca",
    "copper": "#588373",
    "glass": "#7898a6",
    "lamp": "#f4e4b2",
    "Floor": "#6c6a64",
    "button": "#e6e0d2",
}

BRIDGE_Y = 26.00
DOOR_W = 1.40
DOOR_H = 2.30
CAGE_HX = 1.30       # clear inside x = -1.30 .. +1.30 m
CAGE_HZ = 1.35       # clear inside z = -1.35 .. +1.35 m
COL_X = 1.48
COL_Z = 1.52


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        r_name = role.lower()
        rough = 0.25 if r_name == "lamp" else (0.36 if r_name in ("glass", "stainless") else (0.50 if "steel" in r_name or r_name == "copper" else 0.88))
        m[r_name] = oc.mat(r_name, col, rough=rough)

    b = Build("oxgate_river_lift_shaft")
    b.first = m["limestone"]

    # --- 1. Foundation Pit, Lower Landing Slab & Limestone Base Plinth (y = -1.50 .. +3.60 m) ---
    b.box((0.0, -0.76, 0.20), (3.60, 1.48, 4.30), m["limestone_dark"], solid=True)
    # Walkable lower threshold and pit floor flush at y = 0.00 m
    b.box((0.0, -0.04, 0.55), (3.10, 0.08, 4.40), m["floor"], solid=True)

    # Limestone base walls up to y = 3.60 m:
    #   West (-X) wall solid, East (+X) wall solid, North (-Z) lower base solid with high glass window,
    #   South (+Z) front wall has 1.40 x 2.30 m clear walkthrough doorway (x = -0.70 .. +0.70)!
    b.wall("z", -1.46, -1.64, 1.64, 3.60, m["limestone"], thick=0.32, solid=True)
    b.wall("z", 1.46, -1.64, 1.64, 3.60, m["limestone"], thick=0.32, solid=True)
    b.wall("x", -1.50, -1.62, 1.62, 3.60, m["limestone"],
           gaps=((0.0, 1.60, 1.15, 3.20),), thick=0.30, solid=True)
    b.box((0.0, 2.175, -1.50), (1.56, 2.02, 0.06), m["glass"], solid=True)

    # South (+Z) park-landing entrance wall with clear 1.40 x 2.30 m doorway!
    b.wall("x", 1.50, -1.62, 1.62, 3.60, m["limestone"],
           gaps=((0.0, DOOR_W, 0.0, DOOR_H),), thick=0.30, solid=True)
    # Brushed steel portal jambs and lintel header around lower doorway (keeps 1.40 x 2.30 m clear)
    for sx in (-1.0, 1.0):
        b.box((sx * 0.74, 1.15, 1.52), (0.08, 2.30, 0.34), m["steel_dark"])
    b.box((0.0, 2.36, 1.52), (1.64, 0.12, 0.36), m["steel_dark"])
    b.box((0.0, 3.64, 0.0), (3.44, 0.12, 3.48), m["limestone_dark"])

    # Sheltered South Waiting Canopy (z = +1.65 .. +2.95 m, y = 2.74 .. 3.05 m)
    b.box((0.0, 2.78, 2.28), (2.76, 0.12, 1.36), m["steel_dark"], solid=True)
    b.gable((0.0, 2.84, 2.28), (2.86, 1.44), 0.28, m["copper"], ridge="x", ends=m["steel_dark"], solid=False)
    for sx in (-1.15, 1.15):
        b.beam((sx, 2.15, 1.62), (sx, 2.74, 2.76), 0.10, 0.12, m["steel_dark"])
    b.box((0.0, 2.70, 2.18), (0.76, 0.05, 0.28), m["lamp"])

    # East-only lower call-button pedestal (asymmetric, clear of the 1.40 m doorway)
    b.box((1.06, 1.08, 1.70), (0.22, 0.44, 0.08), m["stainless"])
    b.box((1.06, 1.12, 1.75), (0.06, 0.06, 0.03), m["button"])
    b.box((1.06, 1.00, 1.75), (0.06, 0.06, 0.03), m["button"])
    b.box((0.0, 2.52, 1.68), (0.36, 0.12, 0.06), m["lamp"])

    # --- 2. Asymmetric West Control-Room Annex (x = -2.62 .. -1.62 m, y = -1.50 .. +3.18 m) ---
    b.box((-2.12, 0.80, -0.15), (1.02, 4.60, 2.30), m["limestone_dark"], solid=True)
    b.box((-2.14, 3.16, -0.15), (1.12, 0.14, 2.42), m["copper"], solid=True)
    # Recessed steel service door & ventilation louvers on south face of control annex
    b.box((-2.14, 1.05, 1.02), (0.72, 2.02, 0.06), m["steel_dark"])
    for ly in (1.55, 1.70, 1.85):
        b.box((-2.14, ly, 1.06), (0.48, 0.05, 0.03), m["steel"])
    # Exposed galvanized conduit riser running up the northwest exterior column to the penthouse!
    b.box((-1.68, 16.00, -1.36), (0.11, 25.80, 0.11), m["stainless"])

    # --- 3. Four Tall Structural Steel Tower Columns (y = 3.60 .. 29.10 m) ---
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box((sx * COL_X, 16.35, sz * COL_Z), (0.32, 25.50, 0.32), m["steel_dark"], solid=True)

    # Horizontal steel ring-girders dividing the shaft into 6 unequal structural bays
    RING_YS = (3.60, 8.20, 12.80, 17.30, 21.70, 26.00, 28.60)
    for ry in RING_YS:
        for sz in (-1.0, 1.0):
            # Leave north (-Z) ring at y = 26.00 m flush under the upper doorway floor
            if ry == 26.00 and sz < 0:
                continue
            b.box((0.0, ry, sz * COL_Z), (3.24, 0.26, 0.28), m["steel"])
        for sx in (-1.0, 1.0):
            b.box((sx * COL_X, ry, 0.0), (0.28, 0.26, 3.32), m["steel"])

    # --- 4. Glazed Gorge-View Walls vs Asymmetric East Structural Guide-Rail Spine ---
    for idx in range(len(RING_YS) - 1):
        y0, y1 = RING_YS[idx], RING_YS[idx + 1]
        ym, yh = (y0 + y1) / 2.0, y1 - y0 - 0.26

        # West (-X) panoramic river-view glass wall (full height up to headhouse)
        b.box((-1.46, ym, 0.0), (0.06, yh, 2.74), m["glass"], solid=True)
        b.box((-1.46, ym, 0.0), (0.10, 0.08, 2.76), m["steel"])

        # South (+Z) park-view glass wall (solid all the way from y = 3.60 to 28.60 m!)
        b.box((0.0, ym, 1.50), (2.68, yh, 0.06), m["glass"], solid=True)
        b.box((0.0, ym, 1.50), (2.70, 0.08, 0.10), m["steel"])

        # East (+X) mechanical spine: twin car guide rails, counterweight track, and single-diagonal wind brace!
        b.box((1.48, ym, 0.0), (0.05, yh, 2.74), m["glass"], solid=True)
        if idx % 2 == 0:
            b.beam((1.50, y0 + 0.14, -1.36), (1.50, y1 - 0.14, 1.36), 0.13, 0.13, m["steel_dark"])
        else:
            b.beam((1.50, y0 + 0.14, 1.36), (1.50, y1 - 0.14, -1.36), 0.13, 0.13, m["steel_dark"])

        # North (-Z) bridge-facing wall:
        #   - Bays below y = 26.00 m: glazed enclosure with horizontal transoms.
        #   - Top bay (y = 26.00 .. 28.60 m): OPEN 1.40 x 2.30 m walkthrough bridge portal!
        if y0 < 25.90:
            b.box((0.0, ym, -1.50), (2.68, yh, 0.06), m["glass"], solid=True)
            b.box((0.0, ym, -1.50), (2.70, 0.08, 0.10), m["steel"])
        else:
            # Side glass cheeks flanking the 1.40 m upper bridge doorway (x = -1.34..-0.70 and +0.70..+1.34)
            for sx in (-1.0, 1.0):
                b.box((sx * 1.02, BRIDGE_Y + 1.24, -1.50), (0.64, 2.48, 0.12), m["steel"], solid=True)
                b.box((sx * 0.74, BRIDGE_Y + 1.15, -1.50), (0.08, DOOR_H, 0.28), m["steel_dark"])
            # Header lintel above y = 28.30 m
            b.box((0.0, BRIDGE_Y + 2.44, -1.50), (1.56, 0.28, 0.28), m["steel_dark"], solid=True)

    # Continuous vertical car guide-rail T-tracks & counterweight frame inside east (+X) wall
    for gz in (-0.75, 0.75):
        b.box((1.35, 14.30, gz), (0.09, 28.20, 0.11), m["stainless"])
    # Counterweight box parked mid-shaft at y = 14.80 m on the east track (asymmetric detail!)
    b.box((1.34, 14.80, 0.0), (0.14, 2.20, 0.96), m["steel_dark"])

    # --- 5. Upper Bridge-Level Cantilevered Connecting Gangway at y = 26.00 m (-Z North) ---
    # Walkable deck extending from hoistway edge (z = -1.35 m) to bridge balcony (z = -2.95 m)!
    b.box((0.0, BRIDGE_Y - 0.12, -2.15), (2.68, 0.24, 1.64), m["concrete"], solid=True)
    b.box((0.0, BRIDGE_Y - 0.01, -2.15), (2.44, 0.04, 1.60), m["floor"])
    for sx in (-1.18, 1.18):
        b.beam((sx, BRIDGE_Y - 1.45, -1.52), (sx, BRIDGE_Y - 0.22, -2.85), 0.16, 0.22, m["steel_dark"])
        # Side safety guardrails along the connecting gangway (open at -Z bridge end and +Z lift door!)
        b.box((sx, BRIDGE_Y + 0.54, -2.18), (0.10, 1.08, 1.48), m["steel"], solid=True)
        b.box((sx, BRIDGE_Y + 1.08, -2.18), (0.14, 0.07, 1.54), m["stainless"])
    # Upper call-button panel on west door jamb (non-mirrored vs bottom east jamb!)
    b.box((-1.02, BRIDGE_Y + 1.08, -1.66), (0.20, 0.42, 0.06), m["stainless"])
    b.box((-1.02, BRIDGE_Y + 1.12, -1.70), (0.06, 0.06, 0.03), m["button"])

    # --- 6. Overhead Machine Penthouse & Oxidized-Copper Weather Hood (y = 28.60 .. 30.95 m) ---
    b.box((0.0, 29.22, 0.0), (3.32, 1.08, 3.36), m["steel_dark"], solid=True)
    # Offset east motor housing bump-out over counterweight sheave
    b.box((0.55, 29.30, 0.0), (2.35, 1.14, 2.20), m["steel"])
    # Ventilation louvers on machine room faces
    for sz in (-1.69, 1.69):
        for ly in (29.02, 29.22, 29.42):
            b.box((-0.25, ly, sz), (1.70, 0.06, 0.04), m["stainless"])
    # Overhanging gabled oxidized-copper roof canopy (keeps upper bridge portal dry!)
    b.box((0.0, 29.82, -0.45), (3.84, 0.16, 4.70), m["steel_dark"], solid=True)
    b.gable((0.0, 29.90, -0.45), (3.92, 4.78), 0.92, m["copper"], ridge="z", ends=m["steel_dark"], solid=False)
    # Warm soffit beacon over the upper bridge gangway
    b.box((0.0, 29.71, -2.15), (0.84, 0.06, 0.36), m["lamp"])

    notes = (
        "Tall riverside gorge lift shaft (26.00 m vertical travel between the y = 0.00 m park "
        "landing and y = 26.00 m bridge walk; total height 30.82 m plus 1.50 m foundation pit). "
        "Clear 2.60 x 2.70 m hoistway with open 1.40 x 2.30 m walkthrough portals on the south "
        "park landing face (y = 0.00 m, under a copper porch canopy) and north bridge-walk face "
        "(y = 26.00 m, with a 1.60 m cantilevered connecting gangway). Asymmetric west limestone "
        "control room annex, conduit riser, east guide-rail and counterweight spine, panoramic "
        "west and south gorge-view glazing, and copper-roofed machine penthouse. Solid shape: "
        "solid-colonly."
    )
    record = oc.export("oxgate_river_lift_shaft", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_river_lift_shaft",
        (23.0, 12.0, 33.0),
        shots=(("front", 34, 14), ("back", 214, 14)),
        middle=bl((-0.2, 14.8, 0.0)),
    )


if __name__ == "__main__":
    build()
