#!/usr/bin/env python3
"""Oxgate's hospital and its medical blocks, as Godot scenes, from detail drawing 6 (docs/towns/oxgate.md, items 27 and
9: "the hospital, at the crossroads on the east side, its emergency entrance off the cross street behind it, clear of
the shops' queue; medical offices round it, Beepis's name on a wing"; walaby, 2026-12-15: "The hospital").

    python tools/make_oxgate_hospital.py        writes mods/base/blocks/oxgate_hospital_<col><row>.tscn and checks them; when the
        paint (tools/oxgate_painted.py, dress) lost, moved or doubled a building, FAIL and nothing written (--break=moved must FAIL)

The drawing makes the hospital one superblock, Thirteenth to Sixteenth Street and Station Street to University Avenue:
six of the game's squares (x -63 to -61, z 77 and 78). They say "roads": false, so no street runs between them, and the
streets round them are the map's own (ROADS, put into region.json's "roads" by tools/make_region.py): a street is drawn
along a square's side if either square there wants one, or if the map lists it. The land there is flat (31.5 to 31.6 m
at every corner), so a building may reach over its square's edge: the hospital is 160 m long. Each building is Gemini's
model for it, built to stand unturned on its drawing rectangle (art/oxgate_hospital.py, oxgate_emergency.py,
oxgate_hospital_wing.py), and is placed in the square that holds its middle. Do not edit a scene by hand: change this
and run it.
"""
import collections
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import night_glass_tscn                                     # noqa: E402  (a model's glass lit at night)
import oxgate_painted                                       # noqa: E402  (the painted buildings: every scene goes through it)
sys.dont_write_bytecode = True
import plan_oxgate_crossroads as C                          # noqa: E402  (the drawing)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CELL = 100.0
# The mall's rows of bays, by their middle line (z): a double row is 10.8 m across and the aisle between two is 7.3 m,
# so a row every 18.1 m. Four north of the mall where one was painted, three south where one was, each car park with an
# aisle of 10 m or more along both its long sides (a double row's outer bays are driven into from there).
MALL_ROWS_N = (8094.0, 8112.1, 8130.2, 8148.3)
MALL_ROWS_S = (8344.8, 8362.9, 8381.0)
# The hospital's two car parks are 42 m deep (z 7782 to the grass at 7824): no room for two double rows and three
# aisles (43.5 m), so a single row against each long kerb and the double row between them, the aisles 10.2 m. A single
# row is (its middle line, the side its kerb is on). The north row's gaps are the ways in from the drive.
# row is (its middle line, the side its kerb is on, what its gaps are): "way", every gap a way in; "island", every
# gap planted; "mixed", every third gap a way in and the rest planted.
HOSP_ROWS = ((7784.7, "n", "way"), 7803.0, (7821.3, "s", "island"))
# Main Street's two car parks are the strip between the shops' covered walks and Main's pavement, 18 m on the north
# side and 19 m on the south: a row nosed in at the shops' walk, an aisle, a row along the street (5.4 + 7.2 + 5.4 m).
# The street row's gaps are the ways in from Main, one in three, and street trees between.
# (A fourth thing in a row: stretches of x it leaves clear. The north side's shops stand apart, and where 40 m opens
# between two of them there is no walk to nose in at: it is the way through to the lane behind.)
MAIN_N_ROWS = ((7923.7, "n", "island", ((-6180.0, -6140.0),)), (7936.3, "s", "mixed"))
MAIN_S_ROWS = ((7963.7, "n", "mixed"), (7977.3, "s", "island"))
# The medical offices' car park, behind them, is 36 m deep: a kerb row each side and the double row between, the aisles
# 7.2 m (5.4 + 7.2 + 10.8 + 7.2 + 5.4). The street row's gaps are ways in and trees; the offices' side is left open,
# where people walk through to the doors. The clinic's, between the clinic and the home, is 72 m across and 78 m deep:
# three double rows where two were, the aisles 10.2 m, and 12.6 m clear before each building's door.
MED_ROWS = ((7563.7, "n", "mixed"), 7579.0, (7594.3, "s", "way"))
CLINIC_ROWS = (7724.0, 7745.0, 7766.0)
PATH_W = 4.0    # a "paths" entry is (x, z0, z1): a paved walk that wide from a car park's edge to a building's door, where
#                 6 m of grass lay between the two with nothing across it (Windows 389)
# The superblocks: their squares, their title, their buildings (a name, the drawing's label and which of its rectangles,
# Gemini's model, its height for the far view), their car parks (the drawing's label and the z of each double row of
# bays: one row a square at most, to keep under the game's 40 painted rectangles) and whether they have the drive and
# the ambulances' apron. Every model was built to stand unturned on its rectangle.
SUPER = {
    "hospital": {"cols": (-63, -62, -61), "rows": (77, 78), "title": "Oxgate County Hospital",
                 "builds": [("Hospital", "hospital", 0, "oxgate_hospital", 26.0), ("Emergency", "emergency", 0, "oxgate_emergency", 10.0),
                            ("Wing", "wing", 0, "oxgate_hospital_wing", 18.3)],
                 # (bay_model, Windows 387: a row along each long kerb and the double row between, where one was painted)
                 "lots": [("visitors", HOSP_ROWS), ("staff", HOSP_ROWS)], "drive": True, "green": {"back": 7824.0, "bay_model": True}},
    "medical": {"cols": (-63, -62, -61), "rows": (76,), "title": "Station Street Medical Offices",
                "builds": [("Offices%d" % (n + 1), "medical", n, "kit_medical_offices", 9.7) for n in range(3)],
                "lots": [("medpark", MED_ROWS)], "drive": False, "green": {"bay_model": True},
                "paths": [(-6295.0, 7597.0, 7603.0), (-6200.0, 7597.0, 7603.0), (-6105.0, 7597.0, 7603.0)]},
    "clinic": {"cols": (-60,), "rows": (77, 78), "title": "Oxgate Outpatient Clinic and Prairie View Home",
               "builds": [("Clinic", "medical", 3, "oxgate_clinic", 14.9), ("NursingHome", "nursing", 0, "oxgate_nursing_home", 11.7)],
               "lots": [("clinicpark", CLINIC_ROWS)], "drive": False, "green": {"bay_model": True},
               "paths": [(-6000.0, 7700.0, 7706.0), (-6000.0, 7784.0, 7790.0)]},
    # Main Street's two sides between the crossroads and the hospital's quarter (drawing 6: a drag, its businesses 18 m
    # back behind a car park along Main). Packed as walaby asked of the strip ("the lots are too spacious ... an anchor
    # store and make money renting the rest of it"): the drawing's businesses where it puts them, the gaps between them
    # rented bays (6 m kit shops) on the same front line, the south side's longest gap a grocery as its anchor.
    "mainnorth": {"cols": (-63, -62, -61), "rows": (79,), "title": "Main Street North",
                  "builds": [("Hotel", "drag", 0, "kit_road_hotel", 13.4), ("Restaurant", "drag", 1, "kit_family_restaurant", 6.7),
                             ("Bank", "drag", 2, "kit_branch_bank", 6.7), ("Florist", "drag", 3, "kit_florist_uniforms", 5.8)],
                  "fills": [("Shops", "unit", -6106.0, 7, 7921.0, "s")],
                  "lots": [("dragpark", MAIN_N_ROWS, 0)], "drive": False, "green": {"back": 7891.0, "bay_model": True}},
    "dealer": {"cols": (-60,), "rows": (79,), "title": "Oxgate Motors on Main",
               "builds": [("Showroom", "drag", 4, "kit_large_showroom", 7.4)],
               "lots": [("dragpark", (7932.9,), 1)], "drive": False, "stock": True, "green": {"back": 7877.0, "islands": False}},
    "mainsouth": {"cols": (-63, -62, -61, -60), "rows": (80,), "title": "Main Street South",
                  "builds": [("DriveIn", "drag", 5, "kit_drive_in_cafe", 5.7, "n"), ("TireCentre", "drag", 6, "kit_tire_centre", 6.8, "n"),
                             ("Restaurant", "drag", 7, "kit_family_restaurant", 6.7, "n"), ("Furniture", "drag", 8, "kit_furniture_store", 7.2, "n")],
                  "fills": [("ShopsA", "unit", -6316.0, 7, 7980.0, "n"), ("ShopsB", "unit", -6242.0, 7, 7980.0, "n"),
                            ("Grocery", "grocery", -6198.0, 1, 7980.0, "n"), ("ShopsC", "unit", -6162.0, 6, 7980.0, "n"),
                            ("ShopsD", "unit", -6104.0, 7, 7980.0, "n"), ("ShopsE", "unit", -6028.0, 11, 7980.0, "n")],
                  "lots": [("dragpark", MAIN_S_ROWS, 2)], "drive": False, "green": {"back": 8008.0, "bay_model": True}},
    "mall": {"cols": (-63, -62, -61, -60), "rows": (81, 82, 83, 84), "title": "Oxgate Mall",
             "builds": [("WaterTower", "tower", 0, "kit_water_tower", 29.4), ("Mall", "mall", 0, "oxgate_mall", 17.0)],
             "lots": [("mallpark", MALL_ROWS_N, 0), ("mallpark", MALL_ROWS_N, 1), ("mallpark", MALL_ROWS_S, 2),
                      ("mallpark", (), 3), ("mallpark", (), 4), ("mallpark", (), 5)],
             "drive": False, "paint": "mall",
             # (green: the two car parks on Court Street begin 14 m back from it and Maple Street's stops 39 m short,
             # the water tower on the grass there; the strips beside the ring road, west to the highway and east to
             # Seventeenth, had no bays and are lawn; trees wherever a square's ground is not painted)
             # (bay_model: the bay lines are Gemini's models laid end to end, not paint, so a car park holds every
             # row it has room for: Windows 386)
             "green": {"trim": {0: (0, 14, 0, 0), 1: (0, 14, 0, 0), 2: (0, 0, 0, -39)}, "grass": (3, 4, 5), "trees": 14, "bay_model": True}},
}
# The mall (drawing 6, item 10; walaby, 2026-12-15: "Yes, the mall"; asked how to get its building, "Site now, Gemini
# models it"): its ring road, its two drives in (from the highway's signal along Mall Drive, z 8250, and from Court
# Street, x -6150), its car parks, and the town's water tower in the south one. The mall itself is not modelled yet
# (staging/gemini/PACK.md has its brief): its footprint is a bare concrete slab until it is.
MALL_X0, MALL_Z0, MALL_X1, MALL_Z1 = -6280.0, 8190.0, -6040.0, 8300.0
SLAB, PAVE_C = "Color(0.62, 0.61, 0.58, 1)", "Color(0.553, 0.553, 0.533, 1)"
# No tree's trunk nearer the mall than a crown's reach (one came through the west store's wall), nor in front of its four docks (Windows, 2027-01-01).
CROWN = 6.0
MALL_CLEAR = [(MALL_X0 - CROWN, MALL_Z0 - CROWN, MALL_X1 + CROWN, MALL_Z1 + CROWN)] + [
    (x - 8.0, z0, x + 8.0, z1) for x in (-6216.0, -6104.0) for z0, z1 in ((MALL_Z0 - 30.0, MALL_Z0), (MALL_Z1, MALL_Z1 + 30.0))]
RING, DRIVE_W = 7.3, 14.0


def _mall_paint():
    """The mall's ring road, its two drives with a pavement each side, and the slab the mall stands on."""
    out = [("MallSlab", (MALL_X0, MALL_Z0, MALL_X1, MALL_Z1), SLAB)]
    x0, z0, x1, z1 = -6300.0, 8170.0, -6020.0, 8320.0       # the ring's middle line
    h = RING / 2
    out += [("RingNorth", (x0 - h, z0 - h, x1 + h, z0 + h), ASPHALT), ("RingSouth", (x0 - h, z1 - h, x1 + h, z1 + h), ASPHALT),
            ("RingWest", (x0 - h, z0 - h, x0 + h, z1 + h), ASPHALT), ("RingEast", (x1 - h, z0 - h, x1 + h, z1 + h), ASPHALT)]
    d = DRIVE_W / 2
    out += [("DriveWest", (-6350.0, 8250.0 - d, x0, 8250.0 + d), ASPHALT),           # from Thirteenth (the highway's Mall Drive)
            ("DriveWestPaveN", (-6350.0, 8250.0 - d - 4.0, x0 - h, 8250.0 - d), PAVE_C),
            ("DriveWestPaveS", (-6350.0, 8250.0 + d, x0 - h, 8250.0 + d + 4.0), PAVE_C),
            ("DriveNorth", (-6150.0 - d, 8050.0, -6150.0 + d, z0), ASPHALT),          # from Court Street
            ("DriveNorthPaveW", (-6150.0 - d - 4.0, 8050.0, -6150.0 - d, z0 - h), PAVE_C),
            ("DriveNorthPaveE", (-6150.0 + d, 8050.0, -6150.0 + d + 4.0, z0 - h), PAVE_C)]
    return out


# A fill's model: its file, its width along the front, its depth, how far its zero is behind its front, its height.
FILLS = {"unit": ("kit_strip_mall_unit", 6.0, 13.2, 7.7, 5.4), "grocery": ("kit_grocery", 34.0, 30.0, 15.0, 7.2)}
FACE = {"s": "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)", "n": "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)"}
ASPHALT, LINE = "Color(0.24, 0.24, 0.25, 1)", "Color(0.9, 0.9, 0.88, 1)"
CARS_MOST, STOCK_MOST = 6, 12    # parked cars a square (tools/make_oxgate_crossroads.py says why)
# The pavement along a superblock's streets. A square here paints its lot to its edge ("paint_reach": 50, so no green
# verge band shows where two of its squares meet), which also covers the band the ground keeps for the pavement
# (core/square.gd: from LOT, 39 m, to the street's kerb, 43 m). So each square paints that band itself on every side
# that faces a street, in the map's pavement colour (walaby, 2026-12-15, watching: "npc is walking where there should
# be sidewalk but it appears there isnt").
PAVEMENT, PAVE_IN, PAVE_OUT = "Color(0.553, 0.553, 0.533, 1)", 39.0, 43.0
STALL, STALL_W = 5.4, 2.7
# Green in the lots (walaby, 2026-12-15, of Oxgate from above: "looking like it was built by a robot on a grid"; item
# 553, point 3: every lot was asphalt kerb to kerb, where a town from above is roofs and green). A superblock with
# "green": its car park stops at "back" (a service lane behind the shops), and the land behind is left to grass and
# scattered trees, as the back of a main street's lots is; and every ISLAND_EVERY bays a planted island two bays wide
# with a tree, as a car park's own rules ask. An island takes the place of one bay line, so a square paints no more.
GRASS = "Color(0.36, 0.42, 0.27, 1)"
ISLAND_EVERY, BACK_TREES, BACK_GAP = 12, 7, 6.0
ASPHALT_MOST = 0.55         # a green superblock's asphalt, as a share of its ground (Main's south side was 78%)
STOCK_ASPHALT_MOST = 0.65   # (a dealer's lot is its stock in rows: no islands, grass only behind the showroom)
TREES = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"],
         "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [7.0, 10.0]}
ISLAND_TREES = dict(TREES, height=[5.0, 7.0])
CARS = ["base:sedan", "base:sedan", "base:pickup"]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.1, 0.1, 0.11, 1)",
           "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# The map's own streets round the superblock, as runs of the grid's corners (corner (i, j) is at ((i - 0.5) * 100,
# (j - 0.5) * 100)): Station Street (z 7650), University Avenue (z 7850), Sixteenth Street (x -6050).
# Rail Street (z 7550), Station Street (z 7650), University Avenue (z 7850), Sixteenth (x -6050) and Seventeenth (x -5950).
ROADS = [[[-63, 76], [-60, 76]], [[-63, 77], [-59, 77]], [[-63, 79], [-59, 79]], [[-60, 76], [-60, 80]], [[-59, 77], [-59, 85]],
         [[-63, 85], [-59, 85]],                            # (Maple Street, z 8450, south of the mall; Seventeenth on to it)
         [[-63, 81], [-59, 81]],                            # (and Court Street, z 8050, south of Main's south side)
         [[-63, 80], [-59, 80]]]                            # Main Street (z 7950) along its two sides: the mile road row_5_1
# is a way and draws no pavement; a block with streets of its own draws one along it (the strip's pads do along the
# highway), but these say "roads": false, so the street is listed here on the same line and their pavement follows it
# (walaby, 2026-12-15, watching: "npc is walking where there should be sidewalk but it appears there isnt").


def rect(label, n=0):
    """The drawing's n-th rectangle with this label: (x0, z0, x1, z1), in metres."""
    L = C.layout()
    found = [r for r in L["buildings"] + L["lots"] if r["label"] == label]
    if len(found) <= n:
        raise KeyError(label)
    xs, zs = [q[0] for q in found[n]["poly"]], [q[1] for q in found[n]["poly"]]
    return min(xs), min(zs), max(xs), max(zs)


def square_of(x, z):
    return int((x + CELL / 2) // CELL), int((z + CELL / 2) // CELL)


def name_of(sb, i, j):
    return "oxgate_%s_%s%d" % (sb, "abcd"[SUPER[sb]["cols"].index(i)], SUPER[sb]["rows"].index(j) + 1)


def drive():
    """The hospital's drive, the drawing's fire lane along z 7775 from Thirteenth to Sixteenth Street: (x0, z0, x1, z1)."""
    for s in C.layout()["streets"]:
        if s["kind"] == "works" and len(s["line"]) == 2 and s["line"][0][1] == s["line"][1][1] == 7775:
            (x0, z), (x1, _) = s["line"]
            return x0, z - s["w"] / 2, x1, z + s["w"] / 2
    raise KeyError("the hospital's drive")


def apron():
    """The ambulances' way from Station Street's kerb to the emergency canopy: the width of the canopy's lane and more."""
    ex0, ez0, ex1, ez1 = rect("emergency")
    return ex0 + 10.0, C.ER_DOOR[1], ex1 - 10.0, ez0


# A row of bays as models (item 553, point 3; Windows 386): a square may hold 40 painted rectangles and a bay line is
# one, so a painted car park had one row. Gemini's kit_bay_rows is a double row of 12 bays as one flat model (32.4 m),
# kit_bay_rows_6 half of it; between two models a planted island two bays wide, as before.
BAY_MODELS = {12: "kit_bay_rows", 6: "kit_bay_rows_6"}
SINGLE = "kit_bay_row_single_12"    # one row of 12 bays, 5.4 m deep: its kerb line to -Z, driven into from +Z
AISLE = 7.2    # (7.3 until Windows 388: two rows of 5.4 m bays and their aisle in Main's 18 m, the 60 ft of a strip's front lot)


def row_plan(n, lead, single=False):
    """A modelled row with room for n bays: [(first bay, bays)] of bays and [first bay] of islands (each two bays).
    Twelve bays then an island, as far as it goes, a six at the end; `lead` starts with the six, so that the islands
    of the next row do not stand in line with this one's."""
    segs, isl, i = [], [], 0
    if single:                                              # twelves only, two bays' gap between them
        while n - i >= 12:
            segs.append((i, 12)); i += 12
            if n - i < 14:
                break
            isl.append(i); i += 2
        return segs, isl, i
    if lead and n >= 8 + 12:
        segs.append((0, 6)); isl.append(6); i = 8
    while n - i >= 12:
        segs.append((i, 12)); i += 12
        if n - i < 8:
            break
        isl.append(i); i += 2
    if n - i >= 6:
        segs.append((i, 6)); i += 6
    elif isl and isl[-1] == i - 2:
        isl.pop(); i -= 2                                   # (no island at the row's very end with nothing after it)
    return segs, isl, i


def rows_of(sb):
    """A bay_model superblock's rows: [(x of bay 0's west line, z, [(first bay, bays)], [island's first bay], side,
    [open gap's first bay])]. side: None for a double row; "n" or "s" for a single row with its kerb on that side.
    A single row's gaps are planted islands or open asphalt, the ways in, as its "way", "island" or "mixed" says."""
    S = SUPER[sb]
    G = S.get("green", {})
    out = []
    for lot in S["lots"]:
        if len(lot) > 2 and lot[2] in G.get("grass", ()):
            continue
        r = lot_rect(lot, G.get("back"), G.get("trim"))
        for k, zc in enumerate(lot[1] if lot[1] is not None else ((r[1] + r[3]) / 2,)):
            zc, side, gaps, clear = (tuple(zc) + ((),))[:4] if isinstance(zc, tuple) else (zc, None, "island", ())
            segs, isl, used = row_plan(int((r[2] - r[0] - 2 * AISLE) // STALL_W), k % 2 == 1, side is not None)   # (an aisle round each end)
            ways = isl if gaps == "way" else [g for q, g in enumerate(isl) if q % 3 == 1] if gaps == "mixed" else []
            x0 = round((r[0] + r[2]) / 2 - used * STALL_W / 2, 2)
            segs = [(i, c) for i, c in segs if not any(a <= x0 + i * STALL_W and x0 + (i + c) * STALL_W <= b for a, b in clear)]
            out.append((x0, zc, segs, [g for g in isl if g not in ways], side, ways))
    return out


def ways_in(sb):
    """Where a car comes in from the superblock's drive: asphalt across the grass between the drive and the car park at
    each gap of a north kerb row [(x0, z0, x1, z1)]. (Seen in Windows 387's first pictures: 3.4 m of grass lay between
    the hospital's drive and both its car parks, all the way along.)"""
    S = SUPER[sb]
    if not S["drive"] or not S.get("green", {}).get("bay_model"):
        return []
    z0 = drive()[3]
    return [(round(x0 + i * STALL_W, 2), z0, round(x0 + (i + 2) * STALL_W, 2), zc - STALL / 2)
            for x0, zc, segs, isl, side, ways in rows_of(sb) if side == "n" for i in ways]


def bay_models(sb):
    """The models of a bay_model superblock's rows: [(model, x, z, side)], each at its middle."""
    return [(SINGLE if side else BAY_MODELS[c], round(x0 + (i + c / 2) * STALL_W, 2), zc, side)
            for x0, zc, segs, isl, side, ways in rows_of(sb) for i, c in segs]


def plan(sb):
    """Everything in the superblock, in world metres: buildings [(name, (model, height), x, z, rect)], paint [(name,
    rect, colour)], bay lines [(x, z, length along z)] and cars [(x, z, kind, colour)]."""
    S = SUPER[sb]
    builds = [(b[0], (b[3], b[4]), (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, r, b[5] if len(b) > 5 else "s")
              for b in S["builds"] for r in [rect(b[1], b[2])]]
    for nm, kind, x0, count, front, face in S.get("fills", []):     # rented bays (or an anchor) on the front line
        model, w, d, back, h = FILLS[kind]
        sgn = 1 if face == "n" else -1                      # facing north the building lies south of its front
        for k in range(count):
            x = x0 + (k + 0.5) * w
            r = (x - w / 2, min(front, front + sgn * d), x + w / 2, max(front, front + sgn * d))
            builds.append(("%s%d" % (nm, k + 1) if count > 1 else nm, (model, h), x, front + sgn * back, r, face))
    paint = [("Drive", drive(), ASPHALT), ("Apron", apron(), ASPHALT)] if S["drive"] else []
    if S.get("paint") == "mall":
        paint += _mall_paint()
    lines, cars = [], []
    rnd = random.Random(sb)
    islands, back = greens(sb)
    in_island = lambda x, z: any(a[0] - 0.05 < x < a[2] + 0.05 and a[1] - 0.05 < z < a[3] + 0.05 for a in islands)
    G = S.get("green", {})
    for lot in S["lots"]:
        lab, rows = lot[0], lot[1]
        if len(lot) > 2 and lot[2] in G.get("grass", ()):
            continue                                        # (a strip with no bays, left as lawn)
        r = lot_rect(lot, back, G.get("trim"))
        # (each its own name: two nodes of one name side by side in a scene leave the second orphaned, and it leaked at
        # exit, "1 resources still in use", where the mall's car parks met in a square: Windows 369)
        paint.append((lab.title() + "Lot" + (str(lot[2] + 1) if len(lot) > 2 else ""), r, ASPHALT))
        if G.get("bay_model"):
            continue                                        # (its rows are below, from rows_of)
        for zc in (rows if rows is not None else ((r[1] + r[3]) / 2,)):   # double rows of bays across it ((): none)
            n = int((r[2] - r[0] - 2.0) // STALL_W)
            x0 = (r[0] + r[2]) / 2 - n * STALL_W / 2
            lines += [(x0 + i * STALL_W, zc, 2 * STALL) for i in range(n + 1)
                      if not any(a[0] + 0.05 < x0 + i * STALL_W < a[2] - 0.05 and a[1] < zc < a[3] for a in islands)]
            for i in range(n):
                for s in (-1, 1):
                    if rnd.random() < (0.8 if S.get("stock") else 0.45) and not in_island(x0 + (i + 0.5) * STALL_W, zc):
                        cars.append((x0 + (i + 0.5) * STALL_W, zc + s * STALL / 2, rnd.choice(CARS), rnd.choice(COLOURS)))
    for x0, zc, segs, isl, side, ways in rows_of(sb) if G.get("bay_model") else ():
        for i, c in segs:                                   # (the lines are the model's: listed for the checks, not painted)
            lines += [(x0 + (i + q) * STALL_W, zc, STALL if side else 2 * STALL) for q in range(c + 1)]
            for q in range(c):
                for s in ((0,) if side else (-1, 1)):
                    if rnd.random() < 0.45:
                        cars.append((x0 + (i + q + 0.5) * STALL_W, zc + s * STALL / 2, rnd.choice(CARS), rnd.choice(COLOURS)))
    paint += [("Island%d" % (n + 1), a, GRASS) for n, a in enumerate(islands)]
    paint += [("WayIn%d" % (n + 1), a, ASPHALT) for n, a in enumerate(ways_in(sb))]
    paint += [("Path%d" % (n + 1), (x - PATH_W / 2, z0, x + PATH_W / 2, z1), PAVE_C) for n, (x, z0, z1) in enumerate(S.get("paths", []))]
    return builds, paint, lines, cars


def lot_rect(lot, back, trim=None):
    """A car park's rectangle, stopped at its superblock's green line (the grass is on the side the line is nearer),
    or drawn in by its own trim (x0, z0, x1, z1 added)."""
    r = rect(lot[0], lot[2] if len(lot) > 2 else 0)
    t = (trim or {}).get(lot[2] if len(lot) > 2 else 0)
    if t:
        r = tuple(a + b for a, b in zip(r, t))
    if back is None:
        return r
    return (r[0], r[1], r[2], min(r[3], back)) if back > (r[1] + r[3]) / 2 else (r[0], max(r[1], back), r[2], r[3])


def greens(sb):
    """A green superblock's planted islands [(x0, z0, x1, z1)] and the line behind which its lot is grass (or None)."""
    S = SUPER[sb]
    if "green" not in S:
        return [], None
    out = []
    back = S["green"].get("back")
    if S["green"].get("bay_model"):
        out = [(round(x0 + i * STALL_W, 2), zc - (STALL / 2 if side else STALL), round(x0 + (i + 2) * STALL_W, 2), zc + (STALL / 2 if side else STALL))
               for x0, zc, segs, isl, side, ways in rows_of(sb) for i in isl]
        return out, back
    for lot in S["lots"]:
        if len(lot) > 2 and lot[2] in S["green"].get("grass", ()):
            continue
        r = lot_rect(lot, back, S["green"].get("trim"))
        for zc in (((r[1] + r[3]) / 2,) if lot[1] is None else lot[1]) if S["green"].get("islands", True) else ():
            n = int((r[2] - r[0] - 2.0) // STALL_W)
            x0 = (r[0] + r[2]) / 2 - n * STALL_W / 2
            for i in range(ISLAND_EVERY // 2, n - 1, ISLAND_EVERY):
                a, b = x0 + i * STALL_W, x0 + (i + 2) * STALL_W
                if square_of(a + 0.01, zc)[0] != square_of(b - 0.01, zc)[0]:
                    a, b = a + 2 * STALL_W, b + 2 * STALL_W     # (not across two squares: each would paint a half)
                out.append((round(a, 2), zc - STALL, round(b, 2), zc + STALL))
    return out, S["green"].get("back")        # (no "back": islands only, the lot as deep as it was)


def trees_off_mall():
    """No scattered tree of a mall square may stand where its crown meets the mall, or before a dock. --break=trees must FAIL."""
    bad = []
    for nm, _, text in STAGED:
        m = re.search(r'^more = (\{.*\})$', text, re.M)
        at = [(i, j) for i in SUPER["mall"]["cols"] for j in SUPER["mall"]["rows"] if name_of("mall", i, j) == nm]
        for s in (json.loads(m.group(1)).get("scatter", []) if m and at else []):
            if s.get("anywhere"):
                continue
            (i, j), (x0, z0, x1, z1) = at[0], s["area"]
            for x in range(math.ceil(x0), math.floor(x1) + 1, 2):
                for z in range(math.ceil(z0), math.floor(z1) + 1, 2):
                    if any(a[0] < x + i * CELL < a[2] and a[1] < z + j * CELL < a[3] for a in MALL_CLEAR) and not any(c[0] <= x <= c[2] and c[1] <= z <= c[3] for c in s["clear"]):
                        bad.append((nm, x, z))
    print("  trees clear of the mall and its docks: %s" % ("%d spots where one could stand, %s" % (len(bad), bad[0]) if bad else "all"))
    return not bad


def mall_clear(i, j):
    """The mall's clear ground for trees in square (i, j), in the square's own metres. --break=trees: none."""
    out = [(max(a[0] - i * CELL, -50.0), max(a[1] - j * CELL, -50.0), min(a[2] - i * CELL, 50.0), min(a[3] - j * CELL, 50.0)) for a in MALL_CLEAR]
    return [] if BREAK == "trees" else [[round(q, 2) for q in a] for a in out if a[2] > a[0] and a[3] > a[1]]


def scatter(sb, i, j):
    """A green superblock's trees in square (i, j), in the square's own metres: one on each island, and a ragged few
    on the grass behind the lot, clear of the pavement along the street behind."""
    islands, back = greens(sb)
    if "green" not in SUPER[sb]:
        return []
    mx, mz = i * CELL, j * CELL
    out = []
    for n, a in enumerate(islands):
        cx, cz = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
        if square_of(cx, cz) == (i, j):
            out.append(dict(ISLAND_TREES, kind="tree", count=1, area=[round(cx - mx - 0.4, 2), round(cz - mz - 2.5, 2), round(cx - mx + 0.4, 2), round(cz - mz + 2.5, 2)],
                            gap=1.0, seed=n + 1, clear=[], anywhere=True))   # (anywhere: a scatter keeps off painted ground, and an island is painted)
    if SUPER[sb]["green"].get("trees"):                     # anywhere in the square that is not painted (a scatter keeps off paint)
        out.append(dict(TREES, kind="tree", count=SUPER[sb]["green"]["trees"], area=[-49.0, -49.0, 49.0, 49.0], gap=8.0,
                        seed=200 + (i * 7 + j) % 50, clear=mall_clear(i, j) if sb == "mall" else []))
    if back is None:
        return out
    rows = SUPER[sb]["rows"]
    south = back > (min(rows) + max(rows)) / 2 * CELL       # the grass lies south of the line, or north of it
    z0, z1 = (back - mz + 4.0, 36.5) if south else (-36.5, back - mz - 4.0)
    if z1 - z0 > 6.0:
        out.append(dict(TREES, kind="tree", count=max(2, round(BACK_TREES * (z1 - z0) / 24.5)), area=[-46.0, round(z0, 2), 46.0, round(z1, 2)],
                        gap=BACK_GAP, seed=100 + (i * 7 + j) % 50, clear=[]))
    return out


# The ring of street lamps the game stands round every square with a pavement (core/square.gd, lamp_spots: eight posts,
# POST_RING metres out from its middle along each side and at each corner). Inside a superblock a big building reaches over
# its square's edge, and a post there would stand inside it (Iteration 1002's guest, on foot in the hospital, walked into
# one): a block leaves such posts out ("lamps_out").
POST_RING = CELL / 2 - 7.0 - 0.4                                # (core/square.gd: half a square, less ROAD_HALF and 0.4)
POSTS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0), "ne": (1, -1), "se": (1, 1), "sw": (-1, 1), "nw": (-1, -1)}
POST_CLEAR = 0.5                                            # m kept between a post and a building's wall


def posts_inside(i, j, builds):
    """The ring posts of square (i, j) that would stand inside one of `builds`' rectangles, or within POST_CLEAR of it."""
    at = lambda d: (i * CELL + d[0] * POST_RING, j * CELL + d[1] * POST_RING)
    return [n for n, d in POSTS.items() if any(r[0] - POST_CLEAR < at(d)[0] < r[2] + POST_CLEAR and r[1] - POST_CLEAR < at(d)[1] < r[3] + POST_CLEAR
                                                for r in (b[4] for b in builds))]


def posts_in(i, j, builds):
    """The posts a square's scene leaves out ("lamps_out"). --break=lamps leaves none out: the check must FAIL."""
    return [] if BREAK == "lamps" else posts_inside(i, j, builds)


def lamps_inside(text, i, j, builds):
    """The ring posts a written scene still stands inside a building: those inside less its "lamps_out"."""
    m = re.search(r"^more = (.*)$", text, re.M)
    out = json.loads(m.group(1)).get("lamps_out", []) if m else []
    return [n for n in posts_inside(i, j, builds) if n not in out]


# Lamps inside, lit day and night (RoomLight: core/city.gd _light_rooms): name, metres from the building's middle, height, energy, reach.
# The mall's hall and stores were dark behind lit shop windows (Windows, 2027-01-01). Walls don't stop this light: no store lamp's reach ends more than SPILL outside its store.
ROOM_LAMPS = {"oxgate_mall": [("WingWestOut", -58, 6.0, 0, 3.0, 19.0), ("WingWestIn", -34, 6.0, 0, 3.0, 19.0), ("WingEastIn", 34, 6.0, 0, 3.0, 19.0), ("WingEastOut", 58, 6.0, 0, 3.0, 19.0),
                              ("CourtWest", -10, 6.5, 0, 3.0, 19.0), ("CourtEast", 10, 6.5, 0, 3.0, 19.0), ("EntryNorth", 0, 6.0, -36, 2.5, 16.0), ("EntrySouth", 0, 6.0, 36, 2.5, 16.0)]
              # the two big stores, each 50 by 110 m under a 5 m ceiling: two weak lamps left the floor and shelves dark, and strong ones burnt a white patch on the ceiling over them: STORE_FADE (Windows, 2027-01-01)
              + [("Store%s%s%s" % (side, row, col), x, 3.4, z, 0.8, 14.0) for side, xs in (("West", (-106, -84)), ("East", (84, 106))) for col, x in zip("AB", xs) for row, z in (("North", -41), ("MidNorth", -14), ("MidSouth", 14), ("South", 41))]
              # The short lamps stop at the walls. Three down the middle light the gaps between their pools.
              + [("Store%s%sCenter" % (side, row), x, 3.4, z, 0.65, 24.0) for side, x in (("West", -95), ("East", 95))
                 for row, z in (("North", -27.5), ("Mid", 0), ("South", 27.5))]}
STORE_CEILING = 5.0
SPILL = 0.0                                                   # m: the grass beside the blank wall caught the light at night
STORE_FADE = 0.2                                              # how fast a store lamp's light falls off (1 is the engine's own): slow, so the ceiling 1.6 m over it gets little more than the floor
STORE_REACH = 24.0                                            # m: no spot on a big store's floor is farther than this from a lamp, on the ground


def room_lamps(builds):
    """(node name, world x, height, world z, energy, reach) of every lamp inside these buildings. --break=halls: none."""
    return [] if BREAK == "halls" else [("RoomLight" + n, bx + x, y, bz + z, e, r) for _, model, bx, bz, _, _ in builds for n, x, y, z, e, r in ROOM_LAMPS.get(oxgate_painted.kit_of(model[0]), [])]


def write_square(sb, i, j, builds, paint, lines, cars):
    nm = name_of(sb, i, j)
    TITLE = SUPER[sb]["title"]
    mx, mz = i * CELL, j * CELL
    mine = lambda x, z: square_of(x, z) == (i, j)
    here_b = [b for b in builds if mine(b[2], b[3])]
    modelled = SUPER[sb].get("green", {}).get("bay_model")
    here_l = [] if modelled else [l for l in lines if mine(l[0], l[1])]
    here_m = [m_ for m_ in bay_models(sb) if mine(m_[1], m_[2])] if modelled else []
    # (at most CARS_MOST parked a square, STOCK_MOST on a dealer's lot: each parked car runs its own script every physics
    # step, and the packed lots put 343 in reach at the crossroads, 11 fps; walaby's lag report, Windows 370)
    here_c = [c for c in cars if mine(c[0], c[1])]
    random.Random(nm).shuffle(here_c)
    here_c = here_c[:STOCK_MOST if SUPER[sb].get("stock") else CARS_MOST]
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m_, m_) for m_ in sorted(set(b[1][0] for b in here_b) | set(m_[0] for m_ in here_m))]
    if any(glassy(b[1][0]) or b[1][0] in NIGHT_LIT for b in here_b):
        out += [night_glass_tscn.EXT]
    out += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % TITLE,
            'ground_color = Color(0.36, 0.42, 0.27, 1)', 'more = ' + json.dumps(dict({"roads": False, "paint_reach": 50}, **({"lamps_out": posts_in(i, j, builds)} if posts_in(i, j, builds) else {}), **({"scatter": scatter(sb, i, j)} if scatter(sb, i, j) else {}))),
            'metadata/_about = "A square of %s, a superblock of Oxgate\'s medical quarter (docs/towns/oxgate.md, detail drawing 6): no streets of its own '
            'inside the superblock, the map\'s round it. Written by tools/make_oxgate_hospital.py: do not edit by hand."' % TITLE, '',
            '[node name="Paint" type="Node3D" parent="."]', '']
    k = 0
    paint = list(paint)
    for dx, dz, side in ((0, -1, "North"), (0, 1, "South"), (-1, 0, "West"), (1, 0, "East")):
        if (i + dx) in SUPER[sb]["cols"] and (j + dz) in SUPER[sb]["rows"]:
            continue                                        # another of its own squares: no street, no pavement
        mid = (PAVE_IN + PAVE_OUT) / 2
        if dz:
            band = (mx - CELL / 2, mz + dz * mid - (PAVE_OUT - PAVE_IN) / 2, mx + CELL / 2, mz + dz * mid + (PAVE_OUT - PAVE_IN) / 2)
        else:
            band = (mx + dx * mid - (PAVE_OUT - PAVE_IN) / 2, mz - CELL / 2, mx + dx * mid + (PAVE_OUT - PAVE_IN) / 2, mz + CELL / 2)
        paint.append(("Pavement" + side, band, PAVEMENT))      # (last, so it lies over the car parks' asphalt)
    for pname, (x0, z0, x1, z1), colour in paint:              # each rectangle's part in this square
        a0, b0 = max(x0, mx - CELL / 2), max(z0, mz - CELL / 2)
        a1, b1 = min(x1, mx + CELL / 2), min(z1, mz + CELL / 2)
        if a1 - a0 < 0.05 or b1 - b0 < 0.05:
            continue
        k += 1
        out += ['[node name="%s" type="Node3D" parent="Paint"]' % pname,
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round((a0 + a1) / 2 - mx, 2), round((b0 + b1) / 2 - mz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(a1 - a0, 2), round(b1 - b0, 2)), 'color = %s' % colour, '']
    for n, (x, z, length) in enumerate(here_l):
        out += ['[node name="Bay%d" type="Node3D" parent="Paint"]' % (n + 1),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (round(x - mx, 2), round(z - mz, 2)),
                'script = ExtResource("paint")', 'size = Vector2(0.12, %s)' % length, 'color = %s' % LINE, '']
    out += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for lab, model, x, z, r, face in here_b:
        out += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (lab, model[0]),
                'transform = ' + FACE[face] % (round(x - mx, 2), 0, round(z - mz, 2)),
                'metadata/pad = false', 'metadata/height = %s' % model[1], 'metadata/walk_in = true', '']
        if glassy(model[0]):                                # its glass lit at night; a painted model's own window list does it
            night_glass_tscn.child(lambda line: out.extend(line.split("\n")), "Buildings/" + lab, share=SHARE.get(model[0], 0.45))      # instead (dress drops this)
        for node, role, day, power in ([] if BREAK == "dark" else NIGHT_LIT.get(model[0], [])):         # what else the building lights at night, every piece of it
            out += ['[node name="%s" type="Node3D" parent="Buildings/%s"]' % (node, lab), 'script = ExtResource("night_glass")',
                    'target = NodePath("..")', 'role = "%s"' % role, 'share = 1.0', 'glass = %s' % day, 'lamp = %s' % SIGN_LAMP, 'power = %s' % power, '']
    here_r = [q for q in room_lamps(builds) if mine(q[1], q[3])]      # (a lamp is its own square's: it shines while somebody is within 130 m of that)
    if here_r:
        out += ['[node name="Lights" type="Node3D" parent="."]', '']
    for name, x, y, z, energy, reach in here_r:
        out += ['[node name="%s" type="OmniLight3D" parent="Lights"]' % name,
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)' % (round(x - mx, 2), y, round(z - mz, 2)),
                'light_color = Color(1, 0.93, 0.8, 1)', 'light_energy = %s' % energy, 'omni_range = %s' % reach] + (['omni_attenuation = %s' % STORE_FADE] if name.startswith("RoomLightStore") and BREAK != "glare" else []) + ['']
    if here_m:                                              # (pad false: paint on the ground, not a building; no collider)
        out += ['[node name="Bays" type="Node3D" parent="."]', '']
    for n, (model, x, z, side) in enumerate(here_m):         # (a single row on a south kerb is turned to face north)
        out += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (n + 1, model),
                'transform = ' + FACE["n" if side == "s" else "s"] % (round(x - mx, 2), 0, round(z - mz, 2)),
                'metadata/pad = false', '']
    if here_c:
        out += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (x, z, kind, colour) in enumerate(here_c):
        out += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1),
                'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0.3, %s)' % (round(x - mx, 2), round(z - mz, 2)),
                'script = ExtResource("spawn")', 'thing = "%s"' % kind, 'use_color = true', 'color = %s' % colour, '']
    bare = "\n".join(out)
    STAGED.append((nm, bare, oxgate_painted.dress(nm, bare)))          # written by check() once every one is staged and compared
    return nm, len(here_b), k + len(here_l), len(here_c)


STAGED = []                                                 # (name, the scene as written here, as dressed in its paintings)


def placed(text):
    """Each building a scene places, as oxgate_painted.check counts them: its node, the model it is a painting of, where it stands."""
    return collections.Counter((q[0], oxgate_painted.kit_of(q[1]), tuple(q[2])) for q in oxgate_painted.buildings(text))


def moved():
    """The staged scenes whose dressing lost, moved or doubled a building. --break=moved first moves one (a made fault)."""
    if BREAK == "moved":
        n = next(n for n, (_, _, t) in enumerate(STAGED) if oxgate_painted.buildings(t))
        name, bare, t = STAGED[n]
        at = oxgate_painted.buildings(t)[0][3]
        STAGED[n] = (name, bare, t[:at] + re.sub(r"[-\d.]+\)", "0.5)", t[at:], count=1))
    bad = []
    for name, bare, dressed in STAGED:
        a, b = placed(bare), placed(dressed)
        if a != b or any(v > 1 for v in b.values()):
            bad.append("%s: %d buildings lost or moved, %d new or doubled" % (name, sum((a - b).values()), sum((b - a).values()) + sum(v - 1 for v in b.values() if v > 1)))
    return bad


# The mall at night (the checker's night pictures, Windows 757: a dark slab north and south, the only light the hall
# through the doors): an open mall lights its entrances. Its glass, every pane (the entrances' vestibule glass and the
# vitrines are the same part as the shop fronts inside, so one share for all), and the blank sign boards over its four
# entrances and both anchors, every board (the kit's sign_panel; the shop boards inside are the same part). It has no
# canopy. {model: [(node, role, colour by day, how bright at full night)]}.
SHARE = {"oxgate_mall": 1.0}
# The boards glow no brighter than the strip's lit signs and in their warm tint (Emmett, on Windows 759's pictures: "plain
# white bars at full brightness"), both read from data: the strip's sign light (tools/make_oxgate_crossroads.py,
# night_nodes) for the tint, and the painted signs' night_light_power (core/look.gd) for the level. A NightGlass pane
# glows at most lamp * power * 1.4 (core/blocks/night_glass.gd: 0.6 + 0.8 of its brightness); a painted sign at most
# its light picture (1) * its colour (1) * night_light_power.
PANE_MOST = 0.6 + 0.8


def _strip_sign():
    """The strip's sign light: (its colour by day, its lamp), as its maker writes them."""
    import make_oxgate_crossroads as X
    lines = X.night_nodes(*next(k for k, v in X.NIGHT_LIT.items() if "Sign" in v))
    at = lines.index(next(q for q in lines if 'parent="Buildings/Sign"' in q))
    get = lambda key: next(q.split(" = ", 1)[1] for q in lines[at:] if q.startswith(key + " = "))
    return get("glass"), get("lamp")


def _painted_sign_power():
    m = re.search(r"uniform float night_light_power = ([\d.]+);", open(os.path.join(HERE, "..", "core", "look.gd"), encoding="utf-8").read())
    return float(m.group(1))


def _rgb(colour):
    return [float(v) for v in re.findall(r"[\d.]+", colour)[:3]]


SIGN_DAY, SIGN_LAMP = _strip_sign()
SIGN_POWER = round(_painted_sign_power() / (PANE_MOST * max(_rgb(SIGN_LAMP))), 2)
NIGHT_LIT = {"oxgate_mall": [("NightSign", "sign_panel", SIGN_DAY, SIGN_POWER if BREAK != "bright" else 1.4)]}


PAINTED_SHOPS = {"oxgate_mall": 30}                         # and inside, every night: the glass and boards of the 20 shops (15 in the picture), the food stalls' boards (5), the lamps over the shops (1) and the stores (9)
PAINTED_LIGHTS = {"oxgate_mall": 11}                         # the painting's: a board on each anchor's front, over its doors and over the entrances, the store windows, the glass by the doors


def materials(g):
    """The materials a model is built with, from its own file (the glTF's JSON chunk): what night_glass.gd finds by name."""
    import struct
    f = os.path.join(HERE, "..", "mods", "base", "models", g + ".glb")
    if not os.path.exists(f):
        return []
    with open(f, "rb") as fh:
        head = fh.read(20)
        return [m.get("name", "") for m in json.loads(fh.read(struct.unpack("<I", head[12:16])[0])).get("materials", [])]


def night_lit():
    """Every NIGHT_LIT light is in the scene of each building of its model, on a part the model has, and the model's glass
    is lit at its SHARE: the lights the mall's night needs. --break=dark writes them out: must FAIL."""
    bad, seen = [], 0
    lists = json.load(open(PAINTED, encoding="utf-8"))["models"]
    for nm, _, text in STAGED:
        for path, g, _, _ in oxgate_painted.buildings(text):
            kit = oxgate_painted.kit_of(g)
            if g != kit and kit in NIGHT_LIT:               # a painting: its boards and doors are in its own list, all of them lit
                seen += 1
                lit = {} if BREAK == "dark" else lists.get(g, {}).get("lit", {})
                if lit.get("share") != 1.0 or len(lit.get("windows", [])) < PAINTED_LIGHTS[kit]:
                    bad.append("%s %s: %d of its %d painted lights, lit at %s" % (nm, path, len(lit.get("windows", [])), PAINTED_LIGHTS[kit], lit.get("share")))
                shops = sum(len(room) for room in lit.get("rooms", [])) if BREAK != "shops" else 0
                if lit.get("rooms_share") != 1.0 or shops < PAINTED_SHOPS[kit]:
                    bad.append("%s %s: %d of the %d lights of its shops inside, lit at %s" % (nm, path, shops, PAINTED_SHOPS[kit], lit.get("rooms_share")))
            for node, role, _, _ in NIGHT_LIT.get(g, []):
                seen += 1
                part = re.search(r'\[node name="%s" type="Node3D" parent="%s"\]\n[^\[]*?role = "%s"' % (node, re.escape(path), role), text)
                if not part or role not in materials(g):
                    bad.append("%s %s: no %s light%s" % (nm, path, role, "" if role in materials(g) else " (the model has no such part)"))
            if g in SHARE and not re.search(r'\[node name="NightGlass" type="Node3D" parent="%s"\]\n[^\[]*?share = %s' % (re.escape(path), SHARE[g]), text):
                bad.append("%s %s: its glass not lit at %s" % (nm, path, SHARE[g]))
    hung = [n for _, _, text in STAGED for n in re.findall(r'\[node name="RoomLight(\w+)" type="OmniLight3D" parent="Lights"\]', text)]
    dark = sorted(n[0] for kit in ROOM_LAMPS for n in ROOM_LAMPS[kit] if hung.count(n[0]) != 1)
    if dark:
        bad.append("no lamp inside at %s" % ", ".join(dark))
    lamps = [n for n in ROOM_LAMPS["oxgate_mall"] if n[0].startswith("Store")] if BREAK != "stores" else [("Store", x, 4.6, z, 2.0, 24.0) for x in (-95, 95) for z in (-24, 24)]      # (--break=stores: the two each that left them dark)
    far = [(x, z) for s in (-1, 1) for x in range(72 * s, 120 * s, 4 * s) for z in range(-52, 53, 4) if min(math.hypot(x - n[1], z - n[3]) for n in lamps) > STORE_REACH]
    if far:
        bad.append("%d spots in the big stores over %.0f m from a lamp, %s" % (len(far), STORE_REACH, far[0]))
    # A store lamp's light on the ceiling over it may be at most 1.5 times what it throws on the floor (at the engine's own fade it was over twice, a white patch). --break=glare must FAIL.
    texts = [text for _, _, text in STAGED if 'name="RoomLightStore' in text]
    for name, y, fade in [m for text in texts for m in re.findall(r'name="(RoomLightStore\w+)".*\ntransform = Transform3D\([^)]*, ([\d.]+), [-\d.]+\)\nlight_color.*\nlight_energy.*\nomni_range.*\n(?:omni_attenuation = ([\d.]+))?', text)]:
        over = (float(y) / (STORE_CEILING - float(y))) ** float(fade or 1.0)
        if over > 1.5:
            bad.append("%s burns its ceiling, %.1f times the floor" % (name, over))
    # (--break=spill: the reach of 26 m they had at first)
    wide = [n[0] for n in lamps if (26.0 if BREAK == "spill" else n[5]) - min(abs(n[1]) - 70.0, 120.0 - abs(n[1]), 55.0 - abs(n[3])) > SPILL] if BREAK != "stores" else []
    if wide:
        bad.append("light through the walls from %s" % ", ".join(wide))
    strip = _painted_sign_power()
    for g, lights in NIGHT_LIT.items():
        for node, role, _, power in lights:
            peak = power * PANE_MOST * max(_rgb(SIGN_LAMP))
            if peak > strip + 0.005:
                bad.append("%s's %s glows up to %.2f, over the strip's signs' %.2f" % (g, role, peak, strip))
    print("  the mall's night lights: %d wanted, %s" % (seen, "; ".join(bad) or "all there, none over the strip's signs (%.2f)" % strip))
    return seen > 0 and not bad


def glassy(g):
    """A model with window glass (its "glass" part, art/data/<model>.json)."""
    f = os.path.join(ART, g + ".json")
    return os.path.exists(f) and "glass" in json.load(open(f, encoding="utf-8"))["roles"]


PAINTED = os.path.join(HERE, "..", "mods", "base", "painted.json")
ART = os.path.join(HERE, "..", "art", "data")


def dark(nm):
    """The buildings of a staged scene (as it will be written) that light no window at night: a painted model with no window list in
    mods/base/painted.json ("lit"), and no NightGlass (core/blocks/night_glass.gd) on a part its model has. A model
    with no glass at all (the water tower's tank) is not counted."""
    text = next(t for n, _, t in STAGED if n == nm)
    lit = json.load(open(PAINTED, encoding="utf-8"))["models"]
    out = []
    for path, g, _, _ in oxgate_painted.buildings(text):
        if not path.startswith("Buildings/") or lit.get(g, {}).get("lit", {}).get("windows"):
            continue
        roles = json.load(open(os.path.join(ART, g + ".json"), encoding="utf-8"))["roles"] if os.path.exists(os.path.join(ART, g + ".json")) else []
        glass = [r for r in roles if r == "glass"]
        mine = [q for q in re.split(r"\n(?=\[)", text) if 'parent="%s"' % path in q and 'ExtResource("night_glass")' in q]
        if glass and not any((re.search(r'^role = "([^"]+)"', q, re.M) or [None, "glass"])[1] in roles for q in mine):
            out.append("%s %s (%s)" % (nm, path, g))
    return out


def cells():
    """The map's cells for the superblocks (tools/make_region.py)."""
    return [{"at": [i, j], "block": "base:" + name_of(sb, i, j)} for sb in SUPER for j in SUPER[sb]["rows"] for i in SUPER[sb]["cols"]
            if os.path.exists(os.path.join(OUT, name_of(sb, i, j) + ".tscn"))]


def roads():
    """The map's own streets round it (tools/make_region.py, region.json "roads")."""
    return ROADS if cells() else []


def check():
    """Each superblock: its buildings inside it and clear of each other and of its drive and car parks; every square
    under 40 painted rectangles. The hospital: the emergency door on Station Street's kerb with its apron to the
    canopy, both car parks on the drive."""
    ok = True
    hit = lambda a, b: a[0] < b[2] - 0.05 and b[0] < a[2] - 0.05 and a[1] < b[3] - 0.05 and b[1] < a[3] - 0.05
    for sb, S in SUPER.items():
        builds, paint, lines, cars = plan(sb)
        sx0, sz0 = min(S["cols"]) * CELL - CELL / 2, min(S["rows"]) * CELL - CELL / 2
        sx1, sz1 = max(S["cols"]) * CELL + CELL / 2, max(S["rows"]) * CELL + CELL / 2
        rects = [(b[0], b[4]) for b in builds]
        outside = [n for n, r in rects if r[0] < sx0 or r[1] < sz0 or r[2] > sx1 or r[3] > sz1]
        over = [(a[0], b[0]) for x, a in enumerate(rects) for b in rects[x + 1:] if hit(a[1], b[1])]
        on_paint = [(n, p[0]) for n, r in rects for p in paint if p[0] not in ("Apron", "MallSlab") and not re.search(r"Lot\d*$", p[0]) and hit(r, p[1])]
        # a car park's bays: no building on them, nor in the aisle before them
        if S.get("green", {}).get("bay_model"):             # (a kerb row has its aisle on one side only: the other is its kerb)
            half = lambda side: STALL / 2 if side else STALL
            bands = [(zc - half(side) - (0 if side == "n" else 6.5), zc + half(side) + (0 if side == "s" else 6.5))
                     for x0, zc, segs, isl, side, ways in rows_of(sb)]
        else:
            bands = [(zc - STALL - 6.5, zc + STALL + 6.5) for zc in sorted({l[1] for l in lines})]
        on_bays = [n for n, r in rects for lo, hi in bands
                   if hit(r, (min(l[0] for l in lines), lo, max(l[0] for l in lines), hi))] if lines else []
        on_paint += [(n, "bays") for n in on_bays]
        good = not outside and not over and not on_paint
        if S["drive"]:
            er, ap, dv = rect("emergency"), apron(), drive()
            door = abs(ap[1] - C.ER_DOOR[1]) < 0.01 and abs(ap[3] - er[1]) < 0.01 and er[0] < C.ER_DOOR[0] < er[2]
            reached = all(l[1] <= dv[3] + 7.0 and l[0] < dv[2] and dv[0] < l[2] for l in (rect(lot[0]) for lot in S["lots"]))
            good = good and door and reached
            print("  %s: the emergency door on Station Street's kerb, its apron to the canopy: %s; both car parks on the drive: %s" % (S["title"], door, reached))
        if "green" in S:                                    # green in the lot: under ASPHALT_MOST of it asphalt, no car or bay line on an island
            islands, back = greens(sb)
            black = sum((p[1][2] - p[1][0]) * (p[1][3] - p[1][1]) for p in paint if p[2] == ASPHALT) \
                - sum((a[2] - a[0]) * (a[3] - a[1]) for a in islands)
            share = black / ((sx1 - sx0) * (sz1 - sz0))
            on_island = [c[:2] for c in cars for a in islands if a[0] < c[0] < a[2] and a[1] < c[1] < a[3]]
            good = good and share <= (STOCK_ASPHALT_MOST if S.get("stock") else ASPHALT_MOST) and not on_island \
                and (len(islands) >= 2 * len(S["cols"]) or not S["green"].get("islands", True))
            print("  %s: green: asphalt %.0f%% of the block (at most %.0f%%), %d planted islands, cars on one: %s"
                  % (S["title"], share * 100, (STOCK_ASPHALT_MOST if S.get("stock") else ASPHALT_MOST) * 100, len(islands), on_island or "none"))
        if S.get("green", {}).get("bay_model"):             # rows as models: in their car park, off the islands, an aisle between
            islands, back = greens(sb)
            lots = [lot_rect(lot, back, S["green"].get("trim")) for lot in S["lots"]
                    if not (len(lot) > 2 and lot[2] in S["green"].get("grass", ()))]
            mods = [(m_, (x - 6 * STALL_W * (1 if m_ != BAY_MODELS[6] else 0.5), z - (STALL / 2 if side else STALL),
                          x + 6 * STALL_W * (1 if m_ != BAY_MODELS[6] else 0.5), z + (STALL / 2 if side else STALL)), side)
                    for m_, x, z, side in bay_models(sb)]
            inside = lambda r, a: a[0] <= r[0] + 0.01 and a[1] <= r[1] + 0.01 and r[2] - 0.01 <= a[2] and r[3] - 0.01 <= a[3]
            out_lot = [(m_, round(r[0]), round(r[1])) for m_, r, side in mods if not any(inside(r, a) for a in lots)]
            on_isl = [(m_, round(r[0]), round(r[1])) for m_, r, side in mods for a in islands if hit(r, a)]
            on_each = [(round(a[1][0]), round(a[1][1])) for x, a in enumerate(mods) for b in mods[x + 1:] if hit(a[1], b[1])]
            # every bay is driven into from an aisle: between two rows, round a row's ends, and along a car park's long
            # sides, but for a single row's kerb, which lies on the car park's edge
            tight = []
            for a in lots:
                mine_ = sorted((r[1], r[3], side, m_, r) for m_, r, side in mods if inside(r, a))
                spans = sorted({(q[0], q[1]) for q in mine_})
                tight += [(round(u[1], 1), round(v[0], 1)) for u, v in zip(spans, spans[1:]) if v[0] - u[1] < AISLE - 0.01]
                for z0, z1, side, m_, r in mine_:
                    north, south = r[1] - a[1], a[3] - r[3]
                    # (a kerb row's kerb: the car park's edge, or the front of the shops it is nosed in at)
                    at_n = abs(north) < 0.01 or any(abs(r[1] - q[3]) < 0.01 and q[0] < r[2] and r[0] < q[2] for _, q in rects)
                    at_s = abs(south) < 0.01 or any(abs(r[3] - q[1]) < 0.01 and q[0] < r[2] and r[0] < q[2] for _, q in rects)
                    bad = min(r[0] - a[0], a[2] - r[2]) < AISLE - 0.01 \
                        or (not at_n if side == "n" else north < AISLE - 0.01) \
                        or (not at_s if side == "s" else south < AISLE - 0.01)
                    tight += [(m_, round(r[0]), round(r[1]))] if bad else []
            # a car park whose north kerb is a row of bays is reached from the drive through a gap in that row
            shut = [(round(a[0]), round(a[1])) for a in lots if S["drive"] and any(side == "n" and inside(r, a) for m_, r, side in mods)
                    and not any(a[0] < w[0] and w[2] < a[2] and abs(w[3] - a[1]) < 0.01 and abs(w[1] - drive()[3]) < 0.01 for w in ways_in(sb))]
            tight += [("no way in", q) for q in shut]
            # (and a car park with kerb rows has a gap left open in one of them)
            opens = [(x0 + g * STALL_W, zc) for x0, zc, segs, isl, side, ways in rows_of(sb) for g in ways]
            tight += [("no gap left open", (round(a[0]), round(a[1]))) for a in lots
                      if any(side and inside(r, a) for m_, r, side in mods) and not any(a[0] < x < a[2] and a[1] < z < a[3] for x, z in opens)]
            good = good and not out_lot and not on_isl and not on_each and not tight and len(mods) > 0
            print("  %s: bay rows: %d models in %d rows (%d bays), outside a car park %s, on an island %s, on each other %s, an aisle under %.1f m or no way in %s; %d ways in from the drive"
                  % (S["title"], len(mods), len(rows_of(sb)), sum((1 if side else 2) * c for _, _, segs, _, side, _ in rows_of(sb) for _, c in segs),
                     out_lot or "none", on_isl or "none", on_each or "none", AISLE, tight or "none", len(ways_in(sb))))
        if S.get("paths"):                                  # a walk: from a car park's edge to a building's wall, the door's side
            all_lots = [lot_rect(lot, greens(sb)[1], S.get("green", {}).get("trim")) for lot in S["lots"]]
            loose = [(x, z0) for x, z0, z1 in S["paths"]
                     if not (any(a[0] < x < a[2] and (abs(z0 - a[3]) < 0.01 or abs(z1 - a[1]) < 0.01) for a in all_lots)
                             and any(q[0] < x - PATH_W / 2 and x + PATH_W / 2 < q[2] and (abs(z1 - q[1]) < 0.01 or abs(z0 - q[3]) < 0.01) for _, q in rects))]
            good = good and not loose
            print("  %s: %d walks from a car park to a door, not joining the two: %s" % (S["title"], len(S["paths"]), loose or "none"))
        counts = [write_square(sb, i, j, builds, paint, lines, cars) for j in S["rows"] for i in S["cols"]]
        heavy = [c[0] for c in counts if c[2] > 40]
        unlit = [d for c in counts for d in dark(c[0])]
        posted = ["%s %s" % (nm_, ", ".join(q)) for j in S["rows"] for i in S["cols"] for nm_ in [name_of(sb, i, j)]
                  for q in [lamps_inside(next(t for n, _, t in STAGED if n == nm_), i, j, builds)] if q]
        good = good and not posted
        print("  %s: street lamps standing in a building: %s" % (S["title"], "; ".join(posted) or "none"))
        good = good and not heavy and not unlit
        print("  %s: buildings with glass and no window lit at night: %s" % (S["title"], ", ".join(unlit) or "none"))
        print("  %s: %d buildings in %d squares, outside %s, overlapping %s, on a drive or a car park %s; %d cars"
              % (S["title"], len(rects), len(counts), outside or "none", over or "none", on_paint or "none", len(cars)))
        for nm, nb, np_, nc in counts:
            print("    %s: %d buildings, %d painted rectangles of 40%s, %d cars" % (nm, nb, np_, " (TOO MANY)" if np_ > 40 else "", nc))
        if BREAK == "layout":                    # made fault: a layout check fails while nothing has moved
            print("  %s: layout check failed on purpose (broken on purpose: layout)" % S["title"])
            good = False
        ok = ok and good
    ok = night_lit() and ok
    ok = trees_off_mall() and ok
    bad = moved()
    if bad or not ok:                            # write nothing unless every check passed (Gemini's audit of Windows 743)
        why = "; ".join(bad) if bad else "a layout check above failed"
        print("OXGATE_HOSPITAL: FAIL, nothing written: " + why + (" (broken on purpose: %s)" % BREAK if BREAK else ""))
        return False
    for name, _, dressed in STAGED:
        open(os.path.join(OUT, name + ".tscn"), "w", encoding="utf-8", newline="\n").write(dressed)
    print("  every building where it was written, in %d scenes" % len(STAGED))
    print("OXGATE_HOSPITAL: PASS")
    return True


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
