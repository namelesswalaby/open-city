"""Oxgate riverside tall lift shaft: 28.43 m outdoor steel, limestone, and glass hoistway tower.

Measured in game axes (+X east toward bluff, -X west toward river, +Y up, +Z south toward park).
It stands with its middle at x -8177, z 7964.0 and its zero at 1.00 m, so its gangway's north edge
meets the outer edge of the bridge's south walk at z 7961:
  * Serves the 28.43 m between the riverside park landing (y = 0.00 here, 1.00 m in the town; the
    foundation goes down to y = -1.50 m) and Main Street's south bridge walk (y = 28.43 here,
    29.43 m in the town).
  * Clear hoistway cage: 2.60 m wide (x = -1.30 .. +1.30 m) by 2.70 m deep (z = -1.35 .. +1.35 m),
    over a pit 0.20 m deep that the car's 0.14 m floor frame drops into.
  * A walk-through lift: in from the park on the south, out to the bridge on the north. Both
    doorways are 1.40 m clear by 2.30 m high on the shaft's middle (x = 0), as the car's are, and
    each has a sill reaching to z = +-1.27 m, 0.04 m from the car's floor (completely open in
    solid-colonly):
      - Lower park landing portal at y = 0.00 m on the south (+Z) face, sheltered by a cantilevered
        oxidized-copper waiting canopy with warm porch lamp and east call-button pedestal.
      - Upper bridge portal at y = 28.43 m on the north (-Z) face, joined to a cantilevered
        bridge-connection gangway deck (to z = -3.00 m) with steel guardrails.
  * Asymmetric small-town municipal architecture:
      - Coursed limestone base plinth with a west-side (-X) electrical and hydraulic control room
        annex and steel conduit riser up the northwest column.
      - Panoramic river-view glass bays on west (-X) and south (+Z), paired with exposed steel
        guide rails, counterweight channel, and diagonal wind bracing on the east (+X) bluff side.
      - Louvered steel machine penthouse, clear of the car's hoisting yoke at the top landing, crowned
        by a pitched oxidized-copper weather hood at y = 33.50 m.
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

BRIDGE_Y = 28.43
PIT_Y = -0.20         # the shaft's floor under the car
SILL_Z = 1.27         # both door sills reach this near the car, whose floor ends at 1.23
HOUSE_Y = BRIDGE_Y + 2.93   # the machine penthouse's underside: the car stands 2.79 m high on its floor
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
    b.box((0.0, (PIT_Y - 1.50) / 2.0, 0.20), (3.60, PIT_Y + 1.50, 4.30), m["limestone_dark"], solid=True)
    b.box((0.0, PIT_Y + 0.005, 0.0), (2.62, 0.03, 2.72), m["floor"])
    # Walkable lower threshold from the car's edge out through the doorway, flush at y = 0.00 m
    b.box((0.0, PIT_Y / 2.0, (SILL_Z + 2.75) / 2.0), (3.10, -PIT_Y, 2.75 - SILL_Z), m["floor"], solid=True)

    # Limestone base walls up to y = 3.60 m:
    #   West (-X) wall solid, East (+X) wall solid, North (-Z) lower base solid with high glass window,
    #   South (+Z) front wall has 1.40 x 2.30 m clear walkthrough doorway (x = -0.70 .. +0.70)!
    b.wall("z", -1.46, -1.64, 1.64, 3.60, m["limestone"], thick=0.32, bottom=PIT_Y, solid=True)
    b.wall("z", 1.46, -1.64, 1.64, 3.60, m["limestone"], thick=0.32, bottom=PIT_Y, solid=True)
    b.wall("x", -1.50, -1.62, 1.62, 3.60, m["limestone"],
           gaps=((0.0, 1.60, 1.15, 3.20),), thick=0.30, bottom=PIT_Y, solid=True)
    b.box((0.0, 2.175, -1.50), (1.56, 2.02, 0.06), m["glass"], solid=True)

    # South (+Z) park-landing entrance wall with clear 1.40 x 2.30 m doorway!
    b.wall("x", 1.50, -1.62, 1.62, 3.60, m["limestone"],
           gaps=((0.0, DOOR_W, 0.0, DOOR_H),), thick=0.30, solid=True)
    # Brushed steel portal jambs and lintel header around lower doorway (keeps 1.40 x 2.30 m clear)
    for sx in (-1.0, 1.0):
        b.box((sx * 0.74, 1.15, 1.52), (0.08, 2.30, 0.34), m["steel_dark"])
    b.box((0.0, 2.36, 1.52), (1.64, 0.12, 0.36), m["steel_dark"])
    # The plinth's cap, a ring: the car goes up through its middle
    for sg in (-1.0, 1.0):
        b.box((sg * 1.51, 3.64, 0.0), (0.42, 0.12, 3.48), m["limestone_dark"])
        b.box((0.0, 3.64, sg * 1.545), (2.60, 0.12, 0.39), m["limestone_dark"])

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
    b.box((-1.68, (3.10 + HOUSE_Y) / 2.0, -1.36), (0.11, HOUSE_Y - 3.10, 0.11), m["stainless"])

    # --- 3. Four Tall Structural Steel Tower Columns (y = 3.60 m up into the penthouse) ---
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box((sx * COL_X, (3.60 + HOUSE_Y + 0.40) / 2.0, sz * COL_Z), (0.32, HOUSE_Y + 0.40 - 3.60, 0.32), m["steel_dark"], solid=True)

    # Horizontal steel ring-girders dividing the shaft into 6 unequal structural bays
    RING_YS = (3.60, 8.65, 13.70, 18.70, 23.60, BRIDGE_Y, HOUSE_Y - 0.13)
    for ry in RING_YS:
        for sz in (-1.0, 1.0):
            # Leave out the north (-Z) ring at the bridge's level, under the upper doorway floor
            if ry == BRIDGE_Y and sz < 0:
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

        # South (+Z) park-view glass wall (solid all the way up from y = 3.60 m!)
        b.box((0.0, ym, 1.50), (2.68, yh, 0.06), m["glass"], solid=True)
        b.box((0.0, ym, 1.50), (2.70, 0.08, 0.10), m["steel"])

        # East (+X) mechanical spine: twin car guide rails, counterweight track, and single-diagonal wind brace!
        b.box((1.48, ym, 0.0), (0.05, yh, 2.74), m["glass"], solid=True)
        if idx % 2 == 0:
            b.beam((1.50, y0 + 0.14, -1.36), (1.50, y1 - 0.14, 1.36), 0.13, 0.13, m["steel_dark"])
        else:
            b.beam((1.50, y0 + 0.14, 1.36), (1.50, y1 - 0.14, -1.36), 0.13, 0.13, m["steel_dark"])

        # North (-Z) bridge-facing wall:
        #   - Bays below the bridge's level: glazed enclosure with horizontal transoms.
        #   - Top bay: OPEN 1.40 x 2.30 m walkthrough bridge portal!
        if y0 < BRIDGE_Y - 0.1:
            b.box((0.0, ym, -1.50), (2.68, yh, 0.06), m["glass"], solid=True)
            b.box((0.0, ym, -1.50), (2.70, 0.08, 0.10), m["steel"])
        else:
            # Side glass cheeks flanking the 1.40 m upper bridge doorway (x = -1.34..-0.70 and +0.70..+1.34)
            for sx in (-1.0, 1.0):
                b.box((sx * 1.02, BRIDGE_Y + 1.335, -1.50), (0.64, 2.67, 0.12), m["steel"], solid=True)
                b.box((sx * 0.74, BRIDGE_Y + 1.15, -1.50), (0.08, DOOR_H, 0.28), m["steel_dark"])
            # Header lintel above the 2.30 m doorway
            b.box((0.0, BRIDGE_Y + (DOOR_H + 2.67) / 2.0, -1.50), (1.56, 2.67 - DOOR_H, 0.28), m["steel_dark"], solid=True)

    # Continuous vertical car guide-rail T-tracks & counterweight frame inside east (+X) wall
    for gz in (-0.75, 0.75):
        b.box((1.35, (0.20 + HOUSE_Y) / 2.0, gz), (0.09, HOUSE_Y - 0.20, 0.11), m["stainless"])
    # Counterweight box parked mid-shaft at y = 14.80 m on the east track (asymmetric detail!)
    b.box((1.34, 14.80, 0.0), (0.14, 2.20, 0.96), m["steel_dark"])

    # --- 5. Upper Bridge-Level Cantilevered Connecting Gangway at the bridge's level (-Z North) ---
    # Walkable deck from the car's edge (z = -1.27 m) to the bridge's walk (z = -3.00 m)!
    deck_z, deck_l = -(SILL_Z + 3.00) / 2.0, 3.00 - SILL_Z
    b.box((0.0, BRIDGE_Y - 0.12, deck_z), (2.68, 0.24, deck_l), m["concrete"], solid=True)
    b.box((0.0, BRIDGE_Y - 0.01, deck_z), (2.24, 0.03, deck_l - 0.02), m["floor"])
    for sx in (-1.18, 1.18):
        b.beam((sx, BRIDGE_Y - 1.45, -1.52), (sx, BRIDGE_Y - 0.22, -2.85), 0.16, 0.22, m["steel_dark"])
        # Side safety guardrails along the connecting gangway (open at -Z bridge end and +Z lift door!)
        b.box((sx, BRIDGE_Y + 0.54, -2.30), (0.10, 1.08, 1.40), m["steel"], solid=True)
        b.box((sx, BRIDGE_Y + 1.08, -2.30), (0.14, 0.07, 1.40), m["stainless"])
    # Upper call-button panel on west door jamb (non-mirrored vs bottom east jamb!)
    b.box((-1.02, BRIDGE_Y + 1.08, -1.66), (0.20, 0.42, 0.06), m["stainless"])
    b.box((-1.02, BRIDGE_Y + 1.12, -1.70), (0.06, 0.06, 0.03), m["button"])

    # --- 6. Overhead Machine Penthouse & Oxidized-Copper Weather Hood ---
    b.box((0.0, HOUSE_Y + 0.54, 0.0), (3.32, 1.08, 3.36), m["steel_dark"], solid=True)
    # Offset east motor housing bump-out over counterweight sheave
    b.box((0.55, HOUSE_Y + 0.62, 0.0), (2.35, 1.14, 2.20), m["steel"])
    # Ventilation louvers on machine room faces
    for sz in (-1.69, 1.69):
        for ly in (HOUSE_Y + 0.34, HOUSE_Y + 0.54, HOUSE_Y + 0.74):
            b.box((-0.25, ly, sz), (1.70, 0.06, 0.04), m["stainless"])
    # Overhanging gabled oxidized-copper roof canopy (keeps upper bridge portal dry!)
    b.box((0.0, HOUSE_Y + 1.14, -0.45), (3.84, 0.16, 4.70), m["steel_dark"], solid=True)
    b.gable((0.0, HOUSE_Y + 1.22, -0.45), (3.92, 4.78), 0.92, m["copper"], ridge="z", ends=m["steel_dark"], solid=False)
    # Warm soffit beacon over the upper bridge gangway
    b.box((0.0, HOUSE_Y + 1.03, -2.15), (0.84, 0.06, 0.36), m["lamp"])

    notes = (
        "Tall riverside gorge lift shaft (28.43 m vertical travel between the y = 0.00 m park "
        "landing and y = 28.43 m bridge walk; total height 33.50 m plus 1.50 m foundation). Stands "
        "with its middle at x -8177, z 7964.0 and its zero at 1.00 m. Clear 2.60 x 2.70 m hoistway with "
        "a 0.20 m pit; walk-through 1.40 x 2.30 m portals, both on x = 0 with sills 0.04 m from the car: "
        "south park landing face (y = 0.00 m, under a copper porch canopy) and north bridge-walk face "
        "(y = 28.43 m, with a cantilevered connecting gangway to z = -3.00 m). Asymmetric west limestone "
        "control room annex, conduit riser, east guide-rail and counterweight spine, panoramic "
        "west and south gorge-view glazing, and copper-roofed machine penthouse. Solid shape: "
        "solid-colonly."
    )
    record = oc.export("oxgate_river_lift_shaft", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_river_lift_shaft",
        (23.0, 12.0, 35.5),
        shots=(("front", 34, 14), ("back", 214, 14)),
        middle=bl((-0.2, 16.0, 0.0)),
    )


if __name__ == "__main__":
    build()
