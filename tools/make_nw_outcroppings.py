#!/usr/bin/env python3
"""Wend County, Layer 2: the three shopping outcroppings at mile-road crossroads, a square at a time.

The spec is walaby's "Wend County, Layer 2" (2026-12-25). Twelve squares, four round each crossroads:
Lower Wend (x = -4850, z = -4850), Shift-Road (x = -3250, z = -8050) and West County (x = -8050, z = -4850).

    python tools/make_nw_outcroppings.py          writes the twelve scenes and the game check's routes, checks them
                                                  and ends NW_OUTCROPPINGS: PASS or FAIL
    --break=mats | canopy | road | parked | corner | door | props     made faults (nothing is written), each must FAIL
Then tools/make_region.py puts them on the map, and
    godot --headless --path . tools/nw_outcroppings.tscn -- --solo --map=base:region      checks them in the game.

Everything below is in metres from the square's own middle: +x east, +z south. A building's "yaw" turns its front,
which the models have to the south (+z): 0 south, 90 east, 180 north, -45 south-west.
"""
import collections
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import oxgate_painted as P                                  # noqa: E402  (what a model's file holds, and its doorways)
import make_nw_tolvermill as T                              # noqa: E402  (a poster's lines in a scene)

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
ROUTES_FILE = os.path.join(HERE, "nw_outcroppings_routes.json")
SECTIONS = os.path.join(HERE, "map_sections.json")
REGION = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

SETBACK = 10.0              # nothing built, parked or pumped nearer a mile road's middle than this
ROAD = 3.0                  # paint runs to here, under the road's edge
CANOPY_MIN = 4.5            # under a fuel canopy
CARS_MOST = 6               # parked in a square
SIGHT = 30.0                # the clear triangle at a crossroads: this far along each road
PAINT_MOST = 40             # a square (core/blocks/paint.gd)

COLOURS = {"asphalt": "Color(0.24, 0.24, 0.25, 1)", "gravel": "Color(0.62, 0.59, 0.53, 1)", "line": "Color(0.82, 0.82, 0.78, 1)",
           "walk": "Color(0.6, 0.59, 0.56, 1)", "dirt": "Color(0.45, 0.39, 0.31, 1)", "crop": "Color(0.3, 0.42, 0.2, 1)"}
PASTURE = "Color(0.36, 0.42, 0.27, 1)"
RED, BLUE, CREAM, GREY, GREEN, TAN = ("Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)",
                                      "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)")
INK_DARK, INK_CREAM, TEAL = "Color(0.12, 0.14, 0.22, 1)", "Color(0.94, 0.91, 0.82, 1)", "Color(0.04, 0.35, 0.37, 1)"
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
PROP_SIZE = {"base:shelf": (3.0, 0.5), "base:counter": (2.4, 0.7), "base:crate": (1.0, 1.0), "base:cabinet": (0.47, 0.63),
             "base:chair": (0.44, 0.47), "base:table": (1.4, 0.8), "base:fridge": (0.7, 0.71), "base:tire": (0.7, 0.7)}
# A thing's place is its middle (core/blocks/spawn.gd): half its height, over the shops' floors.
PROP_HIGH = {"base:shelf": 1.8, "base:counter": 1.25, "base:crate": 1.0, "base:cabinet": 1.32, "base:chair": 0.9, "base:table": 0.76, "base:fridge": 1.78, "base:tire": 0.22}
FLOOR = 0.16

# Where the walk-in room of each model is (its own metres, x0 z0 x1 z1): the interior props are put inside it.
ROOMS = {
    "omni_mart_shop_painted": (-7.4, -23.4, 7.4, -14.6),
    "kit_grocery_painted": (-16.0, -9.6, 16.0, 12.2),
    "kit_muffler_shop_painted": (-10.6, -5.8, 10.6, 7.4),
    "kit_roadside_diner_painted": (-4.0, -4.3, 4.0, 7.3),
    "kit_gas_station_painted": (-6.8, -7.7, 6.8, -2.0),
}


def building(label, model, x, z, yaw, far, props=()):
    """A shop or a canopy. props: the things put inside it (a building with any is a shop, and must be walked into)."""
    return {"label": label, "model": model, "x": x, "z": z, "yaw": yaw, "far": far, "props": list(props)}


def trees(count, area, seed, gap=8.0, height=(7, 11)):
    return dict(MIXED, kind="tree", count=count, area=list(area), gap=gap, seed=seed, height=list(height), clear=[])


def mouth(edge, at, wide=8.0, lot=42.0):
    """A driveway mouth on one side of the square ("n", "s", "e" or "w"), its middle `at` along that side, flared
    4 m each way at the road: asphalt from `lot` metres out (where the apron ends) to the road's edge."""
    out = []
    for k, (inner, outer, more) in enumerate([(lot, 45.0, 0.0), (45.0, 46.0, 1.2), (46.0, 50.0 - ROAD, 4.0)]):
        a, b = at - wide / 2 - more, at + wide / 2 + more
        sign = 1 if edge in "se" else -1
        lo, hi = sorted((sign * inner, sign * outer))
        box = (a, lo, b, hi) if edge in "ns" else (lo, a, hi, b)
        out.append(("Mouth%s%d" % (edge.upper(), k + 1), "asphalt") + box)
    return out


# The twelve. "corner": the crossroads, at this corner of the square. "roads": the sides a mile road runs along.
# "mouths": (side, where along it, how wide), painted by mouth() and driven in the game.
# "words": (label, x, y, z, yaw, metres a pixel, colour, text). "boards": signs on posts, (label, x, z, yaw, wide, stripes).
# "stands": what is too small to be a building, (label, model, x, z, yaw). "cars": (thing, x, z, yaw, colour).
SQUARES = {
    # ---- Outcropping 1: the Lower Wend crossroads ------------------------------------------------------------
    (-49, -49): {"title": "Omni Mart at the Lower Wend crossroads", "corner": (50, 50),
        "buildings": [building("OmniMart", "omni_mart_shop_painted", 4, 36, 0, "#c9b98f", ["base:shelf", "base:shelf", "base:shelf", "base:counter", "base:fridge", "base:fridge"]),
                      building("Canopy", "omni_mart_canopy_painted", 4, 34, 0, "#d8d2c4")],
        "stands": [("Sign", "omni_mart_sign_painted", -8, 32, 0), ("Dumpsters", "kit_dumpster_pen_painted", -14, 8, 0)],
        "paint": [("Apron", "asphalt", -24, 22, 32, 42), ("Behind", "asphalt", -18, 2, 32, 22), ("EastWay", "asphalt", 32, 26, 42, 34)],
        "mouths": [("s", -10, 8), ("e", 30, 8, 42)],
        "boards": [("BoatFuel", -24, 24, 0, 3.4, False)],
        "words": [("BoatFuelWords", -24, 2.0, 24.09, 0, 0.006, INK_CREAM, "OMNI MART • GAS •\nBOAT FUEL • ICE")],
        "cars": [("base:pickup", -1.5, 34.0, 0, TAN), ("base:sedan", 9.5, 34.0, 180, BLUE), ("base:sedan", -2.0, 26.0, 90, CREAM), ("base:pickup", 12.0, 26.0, 90, GREEN)],
        "lamps": [(-22, 24, 0)]},
    (-48, -49): {"title": "Wend Bait & Marine Supply", "corner": (-50, 50),
        # TODO swap for oxgate_boatyard_store_painted when it is baked: the grocery stands in for it.
        "buildings": [building("BaitAndMarine", "kit_grocery_painted", 2, 13, 0, "#b49a72", ["base:shelf", "base:shelf", "base:fridge", "base:counter", "base:crate", "base:crate"])],
        "stands": [("BayRows", "kit_bay_rows_6_painted", 31, 14, 0), ("Skiff1", "aluminum_skiff", -25, 16, 180), ("Skiff2", "aluminum_skiff", -22, 16, 180), ("Skiff3", "aluminum_skiff", -19, 16, 180)],
        "paint": [("Apron", "gravel", -20, 28, 22, 42), ("BoaterLot", "gravel", 22, 4, 42, 42), ("SkiffYard", "gravel", -28, 10, -20, 30)],
        "mouths": [("s", 2, 8)],
        "words": [("Words", 2, 5.18, 26.2, 0, 0.012, INK_DARK, "WEND BAIT & MARINE SUPPLY")],
        "cars": [("base:pickup", 25.95, 11.3, 0, GREY), ("base:sedan", 31.35, 11.3, 180, RED), ("base:pickup", 34.05, 16.7, 0, BLUE)],
        "lamps": [(-18, 34, 0)]},
    (-49, -48): {"title": "The mileage sign at the Lower Wend crossroads", "corner": (50, -50),
        "buildings": [],
        "boards": [("Mileage", 24, -34, 180, 4.6, False)],
        "words": [("MileageWords", 24, 2.0, -34.09, 180, 0.0046, INK_CREAM, "TOLVERMILL 3 MI •\nLOWER WEND LAUNCH 0.3 MI •\nPORT ACCORD 4 MI")],
        "trees": [trees(9, (-44, -20, 30, 40), 2101)]},
    (-48, -48): {"title": "Mailboxes at the Lower Wend crossroads", "corner": (-50, -50),
        "buildings": [],
        "stands": [("Mailboxes", "kit_mailbox_cluster_painted", -30, -37, 180)],
        "paint": [("Turnaround", "gravel", -40, -36, -18, -28), ("Link", "gravel", -28, -47, -20, -36)],
        "cars": [("base:sedan", -28.0, -32.0, 90, GREY)],
        "trees": [trees(7, (-10, -30, 40, 40), 2102)]},
    # ---- Outcropping 2: the Shift-Road crossroads ------------------------------------------------------------
    (-33, -81): {"title": "Omni Mart, the 24-hour shift stop", "corner": (50, 50),
        "buildings": [building("OmniMart", "omni_mart_shop_painted", 4, 38, 0, "#c9b98f", ["base:shelf", "base:shelf", "base:counter", "base:fridge", "base:table", "base:crate"]),
                      building("Canopy", "omni_mart_canopy_painted", 4, 34, 0, "#d8d2c4")],
        "stands": [("Charger1", "kit_ev_charger", 31, 20, -90), ("Charger2", "kit_ev_charger", 31, 27, -90), ("Dumpsters", "kit_dumpster_pen_painted", -16, 10, 0)],
        "paint": [("Apron", "asphalt", -24, 24, 34, 42), ("Behind", "asphalt", -20, 4, 34, 24)],
        "mouths": [("s", -10, 8), ("e", 30, 8, 34)],
        "words": [("ShiftWords", 4, 5.65, 39.66, 0, 0.007, INK_DARK, "OMNI MART • OPEN 24 HOURS •\nFLEET CHARGING")],
        "cars": [("base:pickup", -1.5, 34.0, 0, GREY), ("base:sedan", 9.5, 34.0, 180, RED), ("base:sedan", 27.0, 20.0, 90, CREAM),
                 ("base:sedan", 27.0, 27.0, 90, BLUE), ("base:pickup", -19.0, 29.0, 0, TAN), ("base:sedan", -15.0, 29.0, 180, GREEN)],
        "lamps": [(-22, 39, 0)]},
    (-32, -81): {"title": "County Line Auto & Farm Supply", "corner": (-50, 50),
        "buildings": [building("CountyLine", "kit_muffler_shop_painted", 4, 17.5, 0, "#a89f8c", ["base:counter", "base:shelf", "base:shelf", "base:tire", "base:crate"])],
        # TODO the machine shed (kit_machine_shed, nine materials) waits for a one-material bake: it does not pass the gate.
        "stands": [("FuelTanks", "kit_fuel_tanks_farm", 28, -14, 90), ("FenceNorth", "kit_fencerow_20_painted", 28, -25, 0),
                   ("FenceWest", "kit_fencerow_20_painted", 17, -14, 90), ("FenceEast", "kit_fencerow_20_painted", 39, -14, -90)],
        "paint": [("Apron", "asphalt", -16, 26, 34, 42), ("EastYard", "gravel", 17, -2, 34, 26), ("DieselPad", "gravel", 19, -23, 37, -2)],
        "mouths": [("s", 2.5, 9)],
        "words": [("Words", 4, 4.82, 25.62, 0, 0.0095, INK_DARK, "COUNTY LINE AUTO & FARM SUPPLY")],
        "cars": [("base:pickup", 23.0, 12.0, 0, GREEN), ("base:sedan", 27.0, 12.0, 180, TAN), ("base:pickup", 31.0, 12.0, 0, BLUE)],
        "lamps": [(-14, 36, 0)]},
    (-33, -80): {"title": "The Shift-Line Diner", "corner": (50, -50),
        "buildings": [building("Diner", "kit_roadside_diner_painted", 8, -21, 180, "#8fa3a6", ["base:table", "base:chair", "base:chair", "base:cabinet"])],
        "stands": [("BayRows", "kit_bay_rows_6_painted", 28, -14, 0)],
        "paint": [("Lot", "gravel", 14, -30, 40, 6), ("Front", "gravel", -2, -38, 20, -30), ("Way", "gravel", 34, -17, 42, -7)],
        "mouths": [("e", -12, 8)],
        "words": [("Words", 8, 3.84, -29.06, 180, 0.0065, INK_DARK, "SHIFT-LINE DINER •\nBREAKFAST ALL DAY")],
        "cars": [("base:sedan", 23.95, -16.7, 0, RED), ("base:pickup", 29.35, -16.7, 180, GREY), ("base:sedan", 32.05, -11.3, 0, CREAM)],
        "lamps": [(36, -26, 0)]},
    (-32, -80): {"title": "Row crops and the Wendwater sign", "corner": (-50, -50),
        "buildings": [],
        "paint": [("Field%d" % k, "dirt" if k % 2 else "crop", -20, -14 + 5 * k, 46, -9 + 5 * k) for k in range(12)],
        "boards": [("Wendwater", -28, -37, 180, 5.0, True)],
        "posters": [("PosterDrawn", -20, -37, 180, "base:wendwater_drawn_wide", 1.2, 1.7, True), ("PosterWendwater", -14, -37, 180, "base:wendwater_wide", 1.2, 1.7, True)],
        "words": [("WendwaterWords", -28, 2.0, -37.09, 180, 0.0046, INK_CREAM, "WENDWATER LABORATORIES —\n1.5 MI EAST —\nEMPLOYEES & DELIVERIES ONLY")]},
    # ---- Outcropping 3: West County Corners -------------------------------------------------------------------
    (-81, -49): {"title": "Westside Hardware & Feed", "corner": (50, 50),
        "buildings": [building("Hardware", "kit_grocery_painted", 8, 15, 0, "#b08a5e", ["base:crate", "base:crate", "base:crate", "base:shelf", "base:counter"])],
        "stands": [("SeedCabinet", "kit_seed_cabinet", 8, 28.9, 0)],
        "paint": [("Apron", "gravel", -34, 31, 30, 42), ("WestLot", "gravel", -34, 4, -11, 31)],
        "mouths": [("s", 8, 8)],
        "overhang": (-16.0, 8.0, -9.4, 26.0),
        "words": [("Words", 8, 5.18, 28.2, 0, 0.0065, INK_DARK, "WESTSIDE HARDWARE & FEED —\nSEED, GRAIN & ORCHARD SUPPLIES")],
        "cars": [("base:pickup", -28.0, 35.0, 0, RED), ("base:pickup", -22.0, 35.0, 180, GREY), ("base:sedan", -4.0, 36.0, 90, GREEN)],
        "lamps": [(-30, 39, 0)]},
    (-80, -49): {"title": "West County Gas & Tire", "corner": (-50, 50),
        # TODO the model has no service bay: the spec's one-car bay waits for a model that has it.
        "buildings": [building("GasAndTire", "kit_gas_station_painted", -19.4, 19.4, -45, "#d8d2c4", ["base:counter", "base:cabinet", "base:tire", "base:tire"])],
        "stands": [("BayRows", "kit_bay_rows_6_painted", 8, 30, 0)],
        "paint": [("Apron", "gravel", -38, 4, -2, 42), ("Lot", "gravel", -2, 20, 18, 42), ("WestWay", "gravel", -42, -4, -34, 8)],
        "mouths": [("s", -14, 8), ("w", 2, 8)],
        "words": [("Words", -25.62, 5.05, 25.62, -45, 0.0085, INK_DARK, "WEST COUNTY GAS & TIRE")],
        "cars": [("base:sedan", 3.95, 27.3, 0, BLUE), ("base:pickup", 9.35, 27.3, 180, TAN), ("base:sedan", 12.05, 32.7, 0, GREY)],
        "lamps": [(16, 39, 0)]},
    (-81, -48): {"title": "The bulletin kiosk at West County Corners", "corner": (50, -50),
        "buildings": [],
        "stands": [("Mailboxes", "kit_mailbox_rural_4", 30, -37, 180), ("Kiosk", "kit_trailhead_kiosk", 20, -36, 180)],
        "paint": [("Turnout", "gravel", 14, -36, 40, -27), ("Link", "gravel", 14, -47, 24, -36)],
        "words": [("Notice", 20, 1.2, -37.0, 180, 0.0016, INK_DARK, "FARMSTAND\nEGGS • CORN • HONEY")],
        "posters": [("PosterTall", 20, -37.0, 180, "base:tolvermill_fest_tall", 0.8, 1.78, False), ("PosterWide", 14.5, -36.5, 180, "base:tolvermill_festival_wide", 1.0, 1.6, True)],
        "cars": [("base:pickup", 33.0, -31.0, -90, TAN)],
        "trees": [trees(6, (-40, -10, 30, 40), 2103)]},
    (-80, -48): {"title": "The field gate at West County Corners", "corner": (-50, -50),
        "buildings": [],
        "stands": [("Fence1", "kit_fencerow_20_painted", -21, -36, 0), ("Gate", "kit_field_gate", -8, -36, 180), ("Fence2", "kit_fencerow_20_painted", 5, -36, 0),
                   ("Fence3", "kit_fencerow_20_painted", 25.2, -36, 0)],
        "trees": [trees(10, (-40, -20, 40, 40), 2104)]},
}


def name_of(sq):
    return "nw_outcrop_%d_%d" % (-sq[0], -sq[1])


def cells():
    """The map's cells for these squares (tools/make_region.py): each square whose scene is written."""
    return [{"at": list(sq), "block": "base:" + name_of(sq)} for sq in sorted(SQUARES)
            if os.path.exists(os.path.join(OUT, name_of(sq) + ".tscn"))]


# ------------------------------------------------------------------ geometry
def turned(mx, mz, x, z, yaw):
    """A model's own (mx, mz) on the square, the model at (x, z) turned yaw degrees."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * mx + s * mz, z - s * mx + c * mz


def rect(x0, z0, x1, z1):
    return (x0, z0), (x1, z0), (x1, z1), (x0, z1)


def outline(model, x, z, yaw):
    """The corners of all a model draws, on the square."""
    lo, hi = P.model(model)["box"]
    return [turned(a, b, x, z, yaw) for a, b in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]


def solid(model, x, z, yaw, y0, y1):
    """The outlines of what stands between two heights in a placed model."""
    return [tuple(turned(px, pz, x, z, yaw) for px, pz in s) for s in P.shadow(P.model(model)["solid"], y0, y1)]


def car_box(c):
    _, x, z, yaw, _ = c
    a, b = (2.3, 1.0) if abs(yaw) == 90 else (1.0, 2.3)
    return rect(x - a, z - b, x + a, z + b)


def clip(poly, a, b, c):
    """The part of a polygon where a x + b z <= c."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def in_sight(poly, corner):
    """Whether any of an outline lies in the crossroads' clear triangle."""
    sx, sz = (1 if corner[0] > 0 else -1), (1 if corner[1] > 0 else -1)
    got = clip(list(poly), sx * -1, sz * -1, SIGHT - (abs(corner[0]) + abs(corner[1])) - 0.01)
    return bool(got)


def road_gap(poly, corner):
    """How near an outline comes to the middle of either mile road of the square."""
    return min(min(abs(corner[0] - p[0]), abs(corner[1] - p[1])) for p in poly)


# ------------------------------------------------------------------ interior props
def flat_near(shapes, r, box, grid):
    out = set()
    for s in shapes:
        x0, x1 = min(p[0] for p in s) - r, max(p[0] for p in s) + r
        z0, z1 = min(p[1] for p in s) - r, max(p[1] for p in s) + r
        for i in range(math.ceil(max(x0, box[0]) / grid), math.floor(min(x1, box[2]) / grid) + 1):
            for k in range(math.ceil(max(z0, box[1]) / grid), math.floor(min(z1, box[3]) / grid) + 1):
                if (i, k) not in out and P.apart((i * grid, k * grid), s) < r - 1e-6:
                    out.add((i, k))
    return out


def flood(free, starts):
    todo, seen = collections.deque(q for q in starts if q in free), {q: None for q in starts if q in free}
    while todo:
        i, k = todo.popleft()
        for q in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if q in free and q not in seen:
                seen[q] = (i, k)
                todo.append(q)
    return seen


GRID, BODY = 0.2, 0.3


_cache = {}


def bare(b):
    """A building by itself: (its own shapes, the box round it, the squares free to walk, the squares of its room)."""
    key = (b["model"], b["x"], b["z"], b["yaw"])
    if key not in _cache:
        pts = outline(b["model"], b["x"], b["z"], b["yaw"])
        box = (min(p[0] for p in pts) - 3, min(p[1] for p in pts) - 3, max(p[0] for p in pts) + 3, max(p[1] for p in pts) + 3)
        cells_ = {(i, k) for i in range(math.ceil(box[0] / GRID), math.floor(box[2] / GRID) + 1) for k in range(math.ceil(box[1] / GRID), math.floor(box[3] / GRID) + 1)}
        own = solid(b["model"], b["x"], b["z"], b["yaw"], 0.3, 1.75)
        free = cells_ - flat_near(own, BODY, box, GRID)
        c, s = math.cos(math.radians(b["yaw"])), math.sin(math.radians(b["yaw"]))
        x0, z0, x1, z1 = ROOMS[b["model"]]
        room = set()
        for q in cells_:
            dx, dz = q[0] * GRID - b["x"], q[1] * GRID - b["z"]
            mx, mz = c * dx - s * dz, s * dx + c * dz
            if x0 <= mx <= x1 and z0 <= mz <= z1:
                room.add(q)
        _cache[key] = (own, box, free, room)
    return _cache[key]


def rim_of(free, box):
    return [q for q in free if q[0] in (math.ceil(box[0] / GRID), math.floor(box[2] / GRID)) or q[1] in (math.ceil(box[1] / GRID), math.floor(box[3] / GRID))]


def walkable(b, extra):
    """Where somebody can walk, from outside, round and into a building: ({square: came from}, the box, the grid's squares
    that are inside its room). extra: outlines of what else stands there."""
    _, box, free, room = bare(b)
    free = free - flat_near(extra, BODY, box, GRID)
    return flood(free, rim_of(free, box)), box, room


def furnish(b, others):
    """Puts a building's props in its room: each against something where it can, out of the way through, and every
    one still to be walked up to. Returns (placed [(thing, x, z, yaw)], their outlines), or None if one has no place."""
    placed, boxes = [], []
    _, box, _, room = bare(b)
    own = solid(b["model"], b["x"], b["z"], b["yaw"], 0.2, 1.6)
    taken_ = flat_near(own, 0.12, box, GRID)
    doors = []
    for fl in (0.0, 0.08, 0.1):
        for d in P.doorways(P.model(b["model"])["solid"], fl):
            doors.append(turned((d[0] + d[2]) / 2, (d[1] + d[3]) / 2, b["x"], b["z"], b["yaw"]))
    start, _, _ = walkable(b, others)
    free = bare(b)[2] - flat_near(others, BODY, box, GRID)
    inside = sorted(room & start.keys())
    if not inside:
        return None
    wall = lambda q: sum((q[0] + i, q[1] + k) not in free for i, k in ((-5, 0), (5, 0), (0, -5), (0, 5)))
    for thing in b["props"]:
        w, d = PROP_SIZE[thing]
        found = None
        candidates = sorted(inside, key=lambda q: (-wall(q), (q[0] * 7 + q[1] * 13) % 97))
        for q in candidates:
            x, z = q[0] * GRID, q[1] * GRID
            if any(math.dist((x, z), door) < 1.6 + w / 2 for door in doors):
                continue
            for yaw in (b["yaw"], b["yaw"] + 90):
                c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                corners = tuple((x + c * a + s * e, z - s * a + c * e) for a, e in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)))
                body = flat_near([corners], 0.02, box, GRID)
                if not body or body & taken_ or not body <= room:
                    continue
                block = flat_near(boxes + [corners], BODY, box, GRID)
                left = free - block
                after = flood(left, rim_of(left, box))
                if len(start.keys() & room) - len(after.keys() & room) > 2.5 * (w + 0.6) * (d + 0.6) / GRID / GRID * (len(boxes) + 1):
                    continue
                if all(any(0.4 < P.apart((q[0] * GRID, q[1] * GRID), ring) < 0.9 for q in after.keys() & room & flat_near([ring], 0.9, box, GRID) - flat_near([ring], BODY + 0.05, box, GRID)) for ring in boxes + [corners]):
                    found = (x, z, yaw, corners, body)
                    break
            if found:
                break
        if found is None:
            return None
        x, z, yaw, corners, body = found
        boxes.append(corners)
        taken_ |= flat_near([corners], 0.15, box, GRID)
        placed.append((thing, x, z, yaw))
    return placed, boxes


def way_to(seen, q):
    """The way a flood came to q, as its turns only: nothing is cut across."""
    out = []
    while q is not None:
        out.append(q)
        q = seen[q]
    out = out[::-1]
    keep = [out[0]]
    for a, b, c in zip(out, out[1:], out[2:]):
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
            keep.append(b)
    keep.append(out[-1])
    return [[round(i * GRID, 2), round(k * GRID, 2)] for i, k in keep]


# ------------------------------------------------------------------ the scenes
def num(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) >= .0005 else "0"


def transform(x, y, z, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return "Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (num(c), num(s), num(-s), num(c), num(x), num(y), num(z))


def paint_of(S):
    out = [p for p in S.get("paint", [])]
    for m in S.get("mouths", []):
        out += mouth(*m)
    return out


def write(sq, S, furniture):
    nm = name_of(sq)
    paint = paint_of(S)
    cars, lamps, stands = S.get("cars", []), S.get("lamps", []), S.get("stands", [])
    boards = S.get("boards", [])
    over = S.get("overhang")
    ext = ['[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]']
    for script, used in (("paint", paint), ("spawn", cars or furniture), ("lamp", lamps), ("poster", S.get("posters"))):
        if used:
            ext.append('[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (script, script))
    models = sorted({b["model"] for b in S["buildings"]} | {s[1] for s in stands})
    ext += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m, m) for m in models]
    subs = []

    def box_mesh(tag, size, colour):
        subs.extend(['[sub_resource type="StandardMaterial3D" id="mat_%s"]' % tag, 'albedo_color = %s' % colour, 'roughness = 0.9', '',
                     '[sub_resource type="BoxMesh" id="box_%s"]' % tag, 'material = SubResource("mat_%s")' % tag, 'size = Vector3(%s, %s, %s)' % tuple(num(v) for v in size), ''])

    nodes = []

    def mesh(parent, label, tag, pos, yaw, extra=()):
        nodes.extend(['[node name="%s" type="MeshInstance3D" parent="%s"]' % (label, parent), 'transform = %s' % transform(pos[0], pos[1], pos[2], yaw),
                      'mesh = SubResource("box_%s")' % tag, *extra, ''])

    if boards or over:
        box_mesh("post", (0.18, 2.6, 0.18), "Color(0.33, 0.23, 0.15, 1)")
    for label, x, z, yaw, wide, stripes in boards:
        box_mesh("face_" + label, (wide, 1.2, 0.08), "Color(0.38, 0.26, 0.16, 1)")
        if stripes:
            box_mesh("stripe_" + label, (wide, 0.12, 0.02), TEAL)
    if over:
        box_mesh("roof", (over[2] - over[0], 0.18, over[3] - over[1]), "Color(0.42, 0.3, 0.2, 1)")
        box_mesh("beam", (0.2, 3.2, 0.2), "Color(0.33, 0.23, 0.15, 1)")

    if paint:
        nodes += ['[node name="Paint" type="Node3D" parent="."]', '']
        for label, colour, x0, z0, x1, z1 in paint:
            nodes += ['[node name="%s" type="Node3D" parent="Paint"]' % label, 'transform = %s' % transform((x0 + x1) / 2, 0, (z0 + z1) / 2, 0),
                      'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(x1 - x0), num(z1 - z0)), 'color = %s' % COLOURS[colour], '']
    if S["buildings"] or stands or boards or over or S.get("words"):
        nodes += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for b in S["buildings"]:
        pad = "shop" if b["model"].startswith("omni_mart") else b["label"].lower()     # (the shop and its canopy stand on one level)
        nodes += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (b["label"], b["model"]), 'transform = %s' % transform(b["x"], 0, b["z"], b["yaw"]),
                  'metadata/pad = "%s"' % pad, 'metadata/height = %.1f' % P.model(b["model"])["box"][1][1], 'metadata/walk_in = true', 'metadata/far_color = "%s"' % b["far"], '']
    for label, model, x, z, yaw in stands:
        nodes += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (label, model), 'transform = %s' % transform(x, 0, z, yaw), 'metadata/pad = false', '']
    for label, x, z, yaw, wide, stripes in boards:
        for side, at in (("L", -wide / 2 + 0.3), ("R", wide / 2 - 0.3)):
            px, pz = turned(at, -0.1, x, z, yaw)
            mesh("Buildings", "%sPost%s" % (label, side), "post", (px, 1.3, pz), yaw, ['metadata/pad = false'])
        mesh("Buildings", label + "Board", "face_" + label, (x, 2.0, z), yaw, ['metadata/pad = false'])
        if stripes:
            for k, y in enumerate((1.46, 2.54)):
                px, pz = turned(0, 0.05, x, z, yaw)
                mesh("Buildings", "%sStripe%d" % (label, k + 1), "stripe_" + label, (px, y, pz), yaw, ['metadata/pad = false'])
    if over:
        x0, z0, x1, z1 = over
        mesh("Buildings", "Overhang", "roof", ((x0 + x1) / 2, 3.3, (z0 + z1) / 2), 0, ['metadata/pad = false'])
        for k, (px, pz) in enumerate(((x0 + 0.2, z0 + 0.2), (x0 + 0.2, (z0 + z1) / 2), (x0 + 0.2, z1 - 0.2))):
            mesh("Buildings", "OverhangPost%d" % (k + 1), "beam", (px, 1.6, pz), 0, ['metadata/pad = false'])
    for label, x, y, z, yaw, size, colour, text in S.get("words", []):
        nodes += ['[node name="%s" type="Label3D" parent="Buildings"]' % label, 'transform = %s' % transform(x, y, z, yaw), 'metadata/pad = false',
                  'pixel_size = %s' % size, 'shaded = true', 'double_sided = false', 'modulate = %s' % colour, 'outline_size = 0', 'font_size = 64', 'text = "%s"' % text, '']
    for label, x, z, yaw, ad, high, middle, legs in S.get("posters", []):
        nodes += T.poster_node(label, "Buildings", 'transform = %s' % transform(x, 0, z, yaw), "poster", ad, high, middle, legs)
    spawned = 0
    if cars:
        nodes += ['[node name="Vehicles" type="Node3D" parent="."]', '']
        for k, (thing, x, z, yaw, colour) in enumerate(cars):
            nodes += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), 'transform = %s' % transform(x, .3, z, yaw), 'script = ExtResource("spawn")',
                      'thing = "%s"' % thing, 'use_color = true', 'color = %s' % colour, '']
    if furniture:
        nodes += ['[node name="Things" type="Node3D" parent="."]', '']
        for label, thing, x, z, yaw in furniture:
            spawned += 1
            nodes += ['[node name="%s%d" type="Node3D" parent="Things"]' % (label, spawned), 'transform = %s' % transform(x, FLOOR + PROP_HIGH[thing] / 2, z, yaw), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    if lamps:
        nodes += ['[node name="Lamps" type="Node3D" parent="."]', '']
        for k, (x, z, yaw) in enumerate(lamps):
            nodes += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), 'transform = %s' % transform(x, 0, z, yaw), 'script = ExtResource("lamp")', '']
    head = ['[gd_scene format=3]', ''] + ext + [''] + subs
    head += ['[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "%s"' % S["title"], 'ground_color = %s' % PASTURE,
             'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": S.get("trees", [])}),
             'metadata/_about = "Wend County\'s outcroppings (Layer 2). Written by tools/make_nw_outcroppings.py: do not edit by hand."', '']
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(head + nodes))


# ------------------------------------------------------------------ the gates
def material_faults(model):
    raw = open(os.path.join(P.MODELS, model + ".glb"), "rb").read()
    doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    mats, imgs = len(doc.get("materials", [])) + (20 if BREAK == "mats" else 0), len(doc.get("images", []))
    out = []
    if mats > 2 or imgs != 1:
        out.append("%s has %d materials and %d images" % (model, mats, imgs))
    if not P.has(model + "_far"):
        out.append("%s has no far version" % model)
    return out


def canopy_clear(model):
    """How high the underside of a canopy is, over where cars go: the lowest flat solid face out past the shop's front."""
    faces = [t for t in P.model(model)["solid"] if len({p[1] for p in t}) == 1 and t[0][1] > 2.0 and (model != "kit_gas_station_painted" or min(p[2] for p in t) > 1.0)]
    low = min(t[0][1] for t in faces)
    return low - (1.0 if BREAK == "canopy" else 0.0)


def check_square(sq, S):
    """(what is wrong, the props placed [(label, thing, x, z, yaw)], the walks for the game)."""
    bad, furniture, walks = [], [], []
    corner = S["corner"]
    cars = S.get("cars", [])
    if BREAK == "parked" and S["buildings"]:
        cars = cars + [("base:sedan", 0.0, -40.0 + k, 0, GREY) for k in range(7)]
    if len(cars) > CARS_MOST:
        bad.append("%d parked cars, and %d is the most" % (len(cars), CARS_MOST))
    if len(paint_of(S)) > PAINT_MOST:
        bad.append("%d painted, and a square can have %d" % (len(paint_of(S)), PAINT_MOST))
    built = [(b["label"], b["model"], b["x"], b["z"], b["yaw"]) for b in S["buildings"]]
    for b in S["buildings"]:
        bad += material_faults(b["model"])
    for b in S["buildings"]:
        if "canopy" in b["model"] or "gas_station" in b["model"]:
            h = canopy_clear(b["model"])
            if h < CANOPY_MIN:
                bad.append("the canopy of %s clears %.2f m" % (b["label"], h))
    standing = [(l, outline(m, x, z, f)) for l, m, x, z, f in built + list(S.get("stands", []))]
    standing += [("car %d" % (k + 1), car_box(c)) for k, c in enumerate(cars)]
    standing += [("sign " + l, [turned(a, b, x, z, f) for a, b in ((-w / 2, -.2), (w / 2, -.2), (w / 2, .2), (-w / 2, .2))]) for l, x, z, f, w, _ in S.get("boards", [])]
    standing += [("poster " + p[0], [turned(a, b, p[1], p[2], p[3]) for a, b in ((-w / 2, -.2), (w / 2, -.2), (w / 2, .2), (-w / 2, .2))])
                 for p in S.get("posters", []) if p[7] for w in [p[5] * (3.0 if p[4].endswith("wide") else 2 / 3)]]
    standing += [("lamp %d" % (k + 1), rect(x - .1, z - .1, x + .1, z + .1)) for k, (x, z, _) in enumerate(S.get("lamps", []))]
    if S.get("overhang"):
        standing.append(("overhang", rect(*S["overhang"])))
    if BREAK == "road":
        standing.append(("a crate by the road", rect(-1, corner[1] - math.copysign(6, corner[1]) - 1, 1, corner[1] - math.copysign(6, corner[1]) + 1)))
    if BREAK == "corner":
        cx, cz = corner[0] - math.copysign(12, corner[0]), corner[1] - math.copysign(12, corner[1])
        standing.append(("a crate at the corner", rect(cx - .5, cz - .5, cx + .5, cz + .5)))
    for label, poly in standing:
        if road_gap(poly, corner) < SETBACK:
            bad.append("%s stands %.1f m from a mile road's middle" % (label, road_gap(poly, corner)))
        if in_sight(poly, corner):
            bad.append("%s stands in the crossroads' sight triangle" % label)
        if max(max(abs(p[0]), abs(p[1])) for p in poly) > 49.0:
            bad.append("%s reaches over the square's edge" % label)
    for t in S.get("trees", []):
        x0, z0, x1, z1 = t["area"]
        if in_sight(rect(x0, z0, x1, z1), corner):
            bad.append("trees may grow in the sight triangle")
        for label, poly in standing:
            if min(p[0] for p in poly) < x1 and x0 < max(p[0] for p in poly) and min(p[1] for p in poly) < z1 and z0 < max(p[1] for p in poly):
                bad.append("trees may grow in %s" % label)
    # what must not stand in each other (flat paint rows lie under cars; a canopy stands over them)
    flat = ("BayRows", "Canopy")
    for i, (a, pa) in enumerate(standing):
        for b, pb in standing[i + 1:]:
            if a in flat or b in flat or (a.startswith("car") and b == "GasAndTire") or "overhang" in (a, b) or "Fence" in a + b or "Gate" in a + b or "FuelTanks" in (a, b):
                continue
            if min(p[0] for p in pa) < max(p[0] for p in pb) and min(p[0] for p in pb) < max(p[0] for p in pa) \
                    and min(p[1] for p in pa) < max(p[1] for p in pb) and min(p[1] for p in pb) < max(p[1] for p in pa):
                # boxes meet: say so only if something solid of one is inside the other
                shapes = lambda n: next(([s for s in solid(m, x, z, f, .3, 1.6)] for l, m, x, z, f in built + list(S.get("stands", [])) if l == n), None)
                sa, sb = shapes(a) or [tuple(pa)], shapes(b) or [tuple(pb)]
                if any(P.apart(p, q) < 0.05 for s in sa for p in s for q in sb) or any(P.apart(p, q) < 0.05 for s in sb for p in s for q in sa):
                    bad.append("%s and %s in one place" % (a, b))
    # the enterable shops
    for b in S["buildings"]:
        if not b["props"]:
            continue
        others = [car_box(c) for c in cars] + [s for l, m, x, z, f in built + list(S.get("stands", [])) if l != b["label"] for s in solid(m, x, z, f, .3, 1.75)]
        if BREAK == "door":
            doors = P.doorways(P.model(b["model"])["solid"], 0.0) or P.doorways(P.model(b["model"])["solid"], 0.08)
            for d in doors:
                cx, cz = turned((d[0] + d[2]) / 2, (d[1] + d[3]) / 2, b["x"], b["z"], b["yaw"])
                others.append(rect(cx - 1.6, cz - 1.6, cx + 1.6, cz + 1.6))
        if BREAK == "props":
            b = dict(b, props=b["props"][:2])
        got = furnish(b, others)
        if got is None:
            bad.append("no room in %s for its props, or no door to walk in by" % b["label"])
            continue
        placed, boxes = got
        if len(placed) < 3:
            bad.append("%s has %d interior props, and needs 3" % (b["label"], len(placed)))
        _, box, free, room = bare(b)
        free = free - flat_near(others, BODY, box, GRID) - flat_near(boxes, BODY + 0.05, box, GRID)     # (a little wider round the props)
        seen = flood(free, rim_of(free, box))
        inside = seen.keys() & room
        if not inside:
            bad.append("%s cannot be walked into" % b["label"])
            continue
        furniture += [(b["label"], t, x, z, f) for t, x, z, f in placed]
        reached = sum(any(0.4 < P.apart((q[0] * GRID, q[1] * GRID), bx) < 0.9 for q in inside) for bx in boxes)
        if reached < len(boxes):
            bad.append("%d of %d props in %s cannot be walked up to" % (len(boxes) - reached, len(boxes), b["label"]))
        # for the game: a walk from outside to the floor beside each prop
        for bx in boxes:
            near = [q for q in inside if 0.4 < P.apart((q[0] * GRID, q[1] * GRID), bx) < 0.9]
            if near:
                walks.append({"label": b["label"], "way": way_to(seen, min(near))})
    return bad, furniture, walks


def drives(S):
    """A car's way in by each mouth: from the road's edge straight to the apron."""
    out = []
    for m in S.get("mouths", []):
        edge, at = m[0], m[1]
        lot = m[3] if len(m) > 3 else 42.0
        a, b = 50.0 - ROAD, lot - 3.0
        sign = 1 if edge in "se" else -1
        out.append([[at, sign * a], [at, sign * b]] if edge in "ns" else [[sign * a, at], [sign * b, at]])
    return out


def check():
    bad, routes = [], {}
    region = json.load(open(REGION, encoding="utf-8"))
    taken = {tuple(c["at"]): c["block"] for c in region["cells"] if not str(c["block"]).startswith("base:nw_outcrop_")}
    bad += ["%s already has %s" % (list(sq), taken[sq]) for sq in SQUARES if sq in taken]
    for sq, S in sorted(SQUARES.items()):
        wrong, furniture, walks = check_square(sq, S)
        print("  %-20s %d buildings, %d cars, %d interior props: %s" % (name_of(sq), len(S["buildings"]), len(S.get("cars", [])), len(furniture), "; ".join(wrong) or "right"))
        bad += ["%s: %s" % (name_of(sq), w) for w in wrong]
        if not BREAK:
            write(sq, S, furniture)
        routes[name_of(sq)] = {"at": list(sq), "buildings": [b["label"] for b in S["buildings"]], "drives": drives(S), "walks": walks, "props": len(furniture),
                               "canopies": [[b["x"], b["z"] + (4.9 if "gas" in b["model"] else 0)] for b in S["buildings"] if "canopy" in b["model"]]
                                           + [list(turned(0, 4.9, b["x"], b["z"], b["yaw"])) for b in S["buildings"] if "gas_station" in b["model"]]}
    if not BREAK:
        rows = ["%s: %s" % (json.dumps(n), json.dumps(r, separators=(",", ":"))) for n, r in routes.items()]
        open(ROUTES_FILE, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n")
        # a way in from a mile road is registered (carry_ways): the squares with mouths
        text = open(SECTIONS, encoding="utf-8").read()
        have = set(json.loads(text)["carry_ways"])
        new = ["base:" + name_of(sq) for sq, S in sorted(SQUARES.items()) if S.get("mouths") and "base:" + name_of(sq) not in have]
        if new:
            at = text.index("]", text.index('"carry_ways": ['))
            text = text[:at].rstrip() + ",\n    " + ",\n    ".join(json.dumps(n) for n in new) + text[at:]
            open(SECTIONS, "w", encoding="utf-8", newline="\n").write(text)
    print("NW_OUTCROPPINGS: %s (%d squares%s)" % ("FAIL" if bad else "PASS", len(SQUARES), ", %d faults, the first: %s" % (len(bad), bad[0]) if bad else ""))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
