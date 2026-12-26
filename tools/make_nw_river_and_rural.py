#!/usr/bin/env python3
"""Wend County, Layer 3: the Wend's launches and boat-dock homesteads, the family farms, the machine-farm belt
and the inland rural squares (docs/towns/nw_river_and_rural.md, docs/towns/nw_spec.md).

    python3 tools/make_nw_river_and_rural.py                writes the scenes, the game checks' routes, checks them
    python3 tools/make_nw_river_and_rural.py --check        the checks only, nothing written (NW_RURAL: PASS or FAIL)
    --break=mats | cars | road | wet | deck | words | door | ponds | lane       made faults (nothing is written), each must FAIL
Then tools/make_region.py puts the squares, the earthworks and the lanes on the map, and
    godot --headless --path . tools/nw_rural_blocks.tscn -- --solo --map=base:region     walks them in the game.

The paper's homestead and launch squares are the ones the river runs through. Each house, yard and dock stands on
the free square beside it on the bank the paper names (HOMES: "paper" and "at").
A lot's own frame: u along the river, v from the quay's edge landward. All of a lot's numbers are in that frame.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import make_nw_outcroppings as O     # noqa: E402  (walking into a painted building: furnish(), outline(), P)
import all_or_nothing                # noqa: E402
import make_nw_tolvermill as T        # noqa: E402  (a poster's lines in a scene)

ROOT = os.path.dirname(HERE)
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
SECTIONS = os.path.join(HERE, "map_sections.json")
ROUTES = os.path.join(HERE, "nw_rural_routes.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CHECK_ONLY = "--check" in sys.argv or bool(BREAK)
O.BREAK = ""                                      # (the maker it borrows from reads the same flag: only this one's faults are made)

GRASS = "Color(0.36, 0.44, 0.27, 1)"
GRAVEL = "Color(0.62, 0.59, 0.53, 1)"
DIRT = "Color(0.47, 0.42, 0.3, 1)"
CROP = "Color(0.3, 0.42, 0.2, 1)"
SOIL = "Color(0.45, 0.39, 0.31, 1)"
CAR_TINTS = ["Color(0.55, 0.17, 0.13, 1)", "Color(0.24, 0.33, 0.42, 1)", "Color(0.68, 0.66, 0.6, 1)", "Color(0.2, 0.28, 0.2, 1)", "Color(0.5, 0.42, 0.28, 1)"]
TIMBER, TIMBER_DARK, CONCRETE, TEAL = "#8a6a48", "#5a4330", "#9a9891", "#0a5a5e"

LOT_Y = 0.8          # a waterside lot's height over the water
HEAD_Y = 2.2         # a lane ends on ground this high (check_ways: 2.0 m or more over water within 30 m of it)
BASIN_BED = -4.4
DEPTH = 24.0         # a lot's depth back from the quay
HALF = 14.0          # and half its length along the river
CHANNEL_HALF = 28.0  # the dredged band, its full depth 6 m inside
CHANNEL_END = -2450.0
MILL = (-6400.0, -6700.0)
CARS_RURAL, CARS_LAUNCH = 3, 6
BAD_WORDS = ["car park", "lorry", "lorries", "kilometre", "kilometer", "kilometers", "metres", "meters", "colour", "centre", "harbour", "petrol", "storey", "neighbour",
             "motorway", "licence", "creamery", "dairy", "cattle", "cow", "cows", "milk", "cheese", "prison", "jail"]
PROPS_INSIDE = {"cabin": ["base:table", "base:chair", "base:cabinet", "base:crate"]}
INSIDE = ["base:table", "base:chair", "base:cabinet", "base:crate"]
# The houses' floors stand up off the ground (read from each model's flat faces): what is in the way inside is
# looked for over that floor, and a thing is stood on it.
FLOORS = {"kit_ranch_house_painted": 0.26, "kit_cape_cod_painted": 0.48, "kit_bungalow_painted": 0.65, "kit_foursquare_painted": 0.7,
          "kit_farmhouse_painted": 0.45, "kit_gable_cottage_painted": 0.55, "kit_house_frame_painted": 0.18, "kit_mobile_home_painted": 0.64,
          "oxgate_sawmill_cabin": 0.45, "oxgate_sawmill_barn_home": 0.2, "oxgate_sawmill_farmhouse": 0.6}
_floor = [0.0]
_solid = O.solid


def _raised(model, x, z, yaw, y0, y1):
    return _solid(model, x, z, yaw, y0 + _floor[0], y1 + _floor[0])


def floor_of(model):
    base = model[:-2] if model[-2:] in ("_b", "_c") else model
    return FLOORS[base]
# Small things that are not buildings or docks: the plain kit is allowed for them.
SMALL = {"kit_mailbox_rural", "kit_mailbox_rural_4", "kit_chain_link_10", "kit_chain_link_gate", "kit_ev_charger", "kit_mast_beacon", "kit_ditch_culvert",
         "kit_hay_bales", "kit_field_gate", "bench", "aluminum_skiff", "kit_fencerow_grown_a", "kit_fencerow_20_painted", "kit_water_fishing_pier", "kit_raised_bed_painted", "tree_oak"}
ENTERABLE = {"oxgate_sawmill_cabin", "oxgate_sawmill_barn_home", "oxgate_sawmill_farmhouse"}

# The homesteads: the paper's square, the square it stands on, the bank, the house, the dock ("dock", "shed": a boat shed
# beside a dock, "pier": the fishing pier), extras, a house to walk into, the table's most cars, the lane's road ("" none).
HOMES = [
    # paper        at           bank  house                          water   extras                     in     cars lane
    ((-94, -88), (-94, -89), "NE", "oxgate_sawmill_cabin", "dock", [], False, 1, ""),
    ((-93, -89), (-94, -88), "SW", "kit_ranch_house_painted", "dock", ["shed", "rowboat"], True, 2, ""),
    ((-90, -86), (-90, -86), "NE", "kit_gable_cottage_painted", "shed", [], False, 2, ""),
    ((-89, -85), (-89, -84), "SW", "kit_cape_cod_painted_b", "dock", [], False, 1, ""),
    ((-87, -83), (-86, -84), "NE", "kit_house_frame_painted", "shed", ["pier", "yard"], True, 2, "old_highway"),
    ((-85, -83), (-86, -82), "SW", "oxgate_sawmill_cabin", "dock", [], False, 1, ""),
    ((-83, -81), (-83, -81), "NE", "kit_bungalow_painted", "dock", [], False, 2, ""),
    ((-82, -80), (-82, -79), "SW", "kit_ranch_house_painted_b", "shed", ["garage"], True, 2, ""),
    ((-77, -77), (-77, -77), "NE", "kit_gable_cottage_painted_b", "dock", ["bench"], False, 2, ""),
    ((-76, -76), (-77, -75), "SW", "kit_mobile_home_painted", "dock", ["shed"], False, 1, ""),
    ((-74, -75), (-74, -75), "NE", "kit_ranch_house_painted_c", "shed", [], True, 2, ""),
    ((-73, -74), (-74, -73), "SW", "oxgate_sawmill_cabin", "dock", [], False, 1, "mill_town_bridge"),
    ((-71, -73), (-71, -73), "NE", "kit_cape_cod_painted", "dock", [], False, 2, ""),
    ((-69, -71), (-70, -70), "SW", "oxgate_sawmill_barn_home", "shed", [], True, 2, "mill_town_bridge"),
    ((-60, -64), (-60, -64), "NE", "kit_gable_cottage_painted_c", "dock", [], False, 2, ""),
    ((-59, -62), (-59, -62), "SW", "oxgate_sawmill_cabin", "dock", [], False, 1, ""),
    ((-56, -60), (-56, -61), "NE", "kit_ranch_house_painted_c", "shed", ["shed"], True, 2, ""),
    ((-55, -59), (-55, -59), "SW", "kit_bungalow_painted_b", "dock", [], False, 1, ""),
    ((-53, -57), (-52, -58), "NE", "oxgate_sawmill_barn_home", "shed", [], True, 2, "col_-3_1"),
    ((-52, -56), (-52, -56), "SW", "kit_cape_cod_painted_c", "dock", [], False, 2, ""),
    ((-49, -54), (-48, -55), "NE", "kit_house_frame_painted", "dock", ["bench"], False, 2, "old_highway"),
    ((-47, -52), (-47, -52), "SW", "oxgate_sawmill_barn_home", "shed", [], True, 2, ""),
    ((-42, -47), (-41, -48), "NE", "kit_ranch_house_painted", "dock", [], False, 2, ""),
    ((-41, -46), (-41, -46), "SW", "oxgate_sawmill_cabin", "dock", ["shed"], False, 1, ""),
    ((-39, -44), (-38, -45), "NE", "kit_house_frame_painted", "shed", [], True, 2, "row_-3_1"),
    ((-37, -42), (-37, -42), "SW", "kit_bungalow_painted_c", "dock", [], False, 1, ""),
    ((-35, -40), (-34, -41), "NE", "kit_ranch_house_painted_b", "shed", ["garage", "pier"], True, 2, "col_-2_1"),
    ((-33, -38), (-33, -38), "SW", "kit_gable_cottage_painted", "dock", [], False, 2, ""),
    ((-31, -35), (-30, -36), "NE", "kit_ranch_house_painted_b", "dock", [], False, 2, ""),
    ((-28, -32), (-28, -32), "SW", "kit_house_frame_painted", "shed", [], True, 2, ""),
]
# The lanes laid by hand, for houses no straight lane from one road reaches: the homestead's square, the road or lane
# it leaves, and its places from there to its parking. Where the parking is in the next square inland (the house's
# own is all river bank), that square gets the cars, the mailbox and the drive ("drive" squares).
# In this order: a lane may leave one listed above it.
LANES = [
    ((-41, -48), "row_-3_1", [(-3950.0, -4850.0), (-3978.9, -4796.1), (-4062.5, -4778.4)]),
    ((-47, -52), "col_-3_1", [(-4850.0, -4950.0), (-4756.8, -5000.5), (-4736.0, -5104.4)]),
    ((-77, -77), "wend_lane_79_79", [(-7828.9, -7962.9), (-7643.2, -7845.2), (-7636.0, -7775.4)]),
    ((-94, -88), "col_-6_1", [(-9650.0, -8550.0), (-9447.0, -8618.3), (-9439.1, -8696.9)]),
    ((-83, -81), "wend_lane_86_84", [(-8524.7, -8457.6), (-8269.3, -8203.8)]),
    ((-77, -75), "wend_lane_74_73", [(-7423.1, -7233.6), (-7505.5, -7244.8), (-7688.9, -7460.7)]),
    ((-28, -32), "col_-2_1", [(-3250.0, -3350.0), (-2904.4, -3162.7)]),
    ((-71, -73), "old_highway", [(-6806.0, -7743.9), (-7012.4, -7376.9)]),
    ((-74, -75), "wend_lane_71_73", [(-6960.8, -7468.6), (-7150.6, -7493.7), (-7324.1, -7536.1)]),
    ((-90, -86), "wend_lane_86_84", [(-8451.9, -8543.9), (-8677.8, -8617.0), (-8911.1, -8661.1)]),
    ((-94, -89), "old_highway", [(-8995.2, -9367.6), (-9311.5, -8976.8)]),
    ((-60, -64), "old_highway", [(-5753.6, -6975.2), (-5936.2, -6604.5), (-5964.8, -6504.1)]),
    ((-30, -36), "old_highway", [(-2430.0, -3896.0), (-2906.6, -3665.2)]),
    ((-56, -61), "wend_lane_52_58", [(-5125.9, -5831.6), (-5334.9, -6132.8), (-5508.9, -6164.9)]),
]
LAUNCHES = [
    {"paper": (-79, -78), "at": (-79, -79), "bank": "NE", "lane": "old_highway", "cars": 4, "title": "Upper Wend Public Boat Launch",
     "sign": "UPPER WEND PUBLIC BOAT LAUNCH •\nNO WAKE NEAR DOCKS"},
    {"paper": (-44, -49), "at": (-45, -49), "bank": "SW", "lane": "row_-3_1", "head": (-4533.0, -4872.0), "cars": 6, "title": "Lower Wend Public Boat Launch",
     "sign": "LOWER WEND PUBLIC BOAT LAUNCH\nBRIDGE CLEARANCE 15 FT"},
]

def num(v):
    return "%g" % (round(v, 3) + 0.0)


# ------------------------------------------------------------------ the river and a lot's frame
_river = None


def river():
    global _river
    if _river is None:
        _river = [tuple(p) for p in next(r for r in json.load(open(MAP, encoding="utf-8"))["rivers"] if r["name"] == "main")["run"]]
    return _river


def nearest(x, z):
    """(distance, point, the flow's direction) of the Wend's middle nearest (x, z)."""
    best = (1e18, None, None)
    for a, b in zip(river(), river()[1:]):
        if abs(a[0] - x) > 600.0:
            continue
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dz)
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / (length * length)))
        p = (a[0] + dx * t, a[1] + dz * t)
        d = math.hypot(x - p[0], z - p[1])
        if d < best[0]:
            best = (d, p, (dx / length, dz / length))
    return best


_map = None


def mapped():
    global _map
    if _map is None:
        _map = json.load(open(MAP, encoding="utf-8"))
    return _map


def land(x, z):
    """The natural land's height (the map's corner heights, before any earthworks)."""
    rows, first = mapped()["heights"]["rows"], mapped()["heights"]["origin"]
    fx, fz = x / 100.0 + 0.5, z / 100.0 + 0.5
    i, j = math.floor(fx), math.floor(fz)
    tx, tz = fx - i, fz - j

    def c(a, b):
        return rows[b - first[1]][a - first[0]]

    return (c(i, j) * (1 - tx) + c(i + 1, j) * tx) * (1 - tz) + (c(i, j + 1) * (1 - tx) + c(i + 1, j + 1) * tx) * tz


def water_near(x, z, within=30.0):
    return any(land(x + r * math.cos(k * math.pi / 12), z + r * math.sin(k * math.pi / 12)) < 0.0 for r in range(0, int(within) + 6, 4) for k in range(24))


class Frame:
    """A lot at the river's natural shoreline: u along the river, v from the quay's edge landward."""

    def __init__(self, sq, bank):
        cx, cz = sq[0] * 100.0, sq[1] * 100.0
        _, p, t = nearest(cx, cz)
        n = (t[1], -t[0])                                  # the flow runs south-east: this is north-east
        if bank == "SW":
            n = (-n[0], -n[1])
        self.p, self.t, self.n, self.half, self.depth, self.a, self.d0 = p, t, n, HALF, DEPTH, 0, 0
        best = None
        for a in range(-60, 61, 4):
            for d0 in range(40, 160, 2):
                self.a, self.d0 = a, d0
                corners_ = [self.at(u, v) for u in (-HALF, HALF) for v in (0.0, DEPTH)]
                if not all(abs(x - cx) <= 49.0 and abs(z - cz) <= 49.0 for x, z in corners_):
                    continue
                front = [land(*self.at(u, 0.0)) for u in (-HALF, 0.0, HALF)]
                back = [land(*self.at(u, DEPTH)) for u in (-HALF, 0.0, HALF)]
                if min(front) < -1.2 or max(front) > 1.6 or min(back) < -0.3 or max(back) > 3.0:
                    continue
                score = abs(sum(front) / 3 + 0.2) * 3 + abs(a) * 0.01 + abs(sum(back) / 3 - 1.0)
                if best is None or score < best[0]:
                    best = (score, d0, a)
        if best is None:
            raise ValueError("no shoreline for a lot on %s's %s bank" % (sq, bank))
        _, self.d0, self.a = best
        self.land = math.degrees(math.atan2(n[0], n[1]))   # a model turned so has its own +z landward
        self.head = None                                   # where a lane can end, above the flood bank
        for v in range(32, 110, 4):
            for u in (0, -12, 12, -24, 24, -36, 36):
                x, z = self.at(u, v)
                if self.head is None and abs(x - cx) < 40 and abs(z - cz) < 40 and land(x, z) >= HEAD_Y and not water_near(x, z):
                    self.head = (x, z)

    def at(self, u, v):
        return (self.p[0] + self.t[0] * (self.a + u) + self.n[0] * (self.d0 + v), self.p[1] + self.t[1] * (self.a + u) + self.n[1] * (self.d0 + v))


_places = None


def places():
    """[(entry, square, Frame)] for the launches and the homesteads."""
    global _places
    if _places is None:
        _places = [(e, e["at"], Frame(e["at"], e["bank"])) for e in LAUNCHES]
        for e, _, f in _places:
            f.head = e.get("head", f.head)         # (a lane's end chosen by hand, so that it leaves its road square: 50 degrees or more)
        laid = {at: (road, pts) for at, road, pts in LANES}
        for h in HOMES:
            f = Frame(h[1], h[2])
            if h[1] in laid:
                h, f.head = h[:8] + (laid[h[1]][0],), laid[h[1]][1][-1]
            _places.append((h, h[1], f))
    return _places


# ------------------------------------------------------------------ the squares' contents
def square(title, kind):
    return {"title": title, "kind": kind, "models": [], "paint": [], "cars": [], "boats": [], "boxes": [], "signs": [], "trees": [],
            "inside": [], "walks": [], "things": [], "posters": []}


def M(s, name, model, x, z, deg=0.0, stand=None):
    s["models"].append({"name": name, "model": model, "x": x, "z": z, "deg": deg % 360.0, "stand": stand})


def P(s, x0, z0, x1, z1, colour):
    s["paint"].append((min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), colour))


def C(s, x, z, deg, kind, colour):
    s["cars"].append((x, z, deg % 360.0, "base:pickup" if kind else "base:sedan", CAR_TINTS[colour % len(CAR_TINTS)]))


def sign(s, name, x, z, deg, text, stand=None, wide=3.2):
    boxes = [{"size": [0.14, 1.9, 0.14], "at": [side, 0.95, -0.08], "color": TIMBER_DARK} for side in (-wide / 2 + 0.2, wide / 2 - 0.2)]
    boxes.append({"size": [wide, 0.9, 0.06], "at": [0, 1.7, -0.08], "color": "#e9e4d2"})
    s["boxes"].append({"name": name, "x": x, "z": z, "deg": deg % 360.0, "boxes": boxes, "stand": stand})
    s["signs"].append({"name": name + "Words", "x": x, "z": z, "deg": deg % 360.0, "text": text, "wide": wide, "stand": stand})


def trees(s, count, x0, z0, x1, z1, seed, gap=7.0):
    s["trees"].append((count, (x0, z0, x1, z1), seed, gap))


def square_of(x, z):
    return (round(x / 100.0), round(z / 100.0))


def paint_path(s, sq, a, b, colour=DIRT, wide=2.4):
    """A path as small squares of paint from a to b (paint lies square to the block)."""
    n = max(1, int(math.dist(a, b) / (wide * 0.9)))
    for i in range(n + 1):
        x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        if abs(x - sq[0] * 100) < 50 - wide and abs(z - sq[1] * 100) < 50 - wide and len(s["paint"]) < 40:
            P(s, x - wide / 2, z - wide / 2, x + wide / 2, z + wide / 2, colour)


def fit_model(s, sq, f, name, model, yaw, spots):
    """The first of these places on the lot where the model stands clear of the others (never over the water)."""
    stand = [corners(m["model"], m["x"], m["z"], m["deg"]) for m in s["models"] if m["stand"] is None]
    for u, v in spots:
        x, z = f.at(u, v)
        shape = corners(model, x, z, yaw)
        back = min((px - f.p[0]) * f.n[0] + (pz - f.p[1]) * f.n[1] for px, pz in shape) - f.d0
        if back > -0.5 and inside_square(shape, sq, 50.0) and not any(meet(shape, q) for q in stand):
            M(s, name, model, x, z, yaw)
            return True
    raise ValueError("no room on %s's lot for %s" % (sq, model))


def home_square(i, h, sq, f):
    paper, _, bank, house, water, extras, enter, most, lane = h
    s = square("Wend County: a homestead on the %s Wend" % ("upper" if paper[1] <= -71 else "lower"), "home")
    face = f.land + 180.0                                        # the house's front, to the water
    dock_u = -1.0
    x, z = f.at(dock_u, -1.0)
    M(s, "Dock", "nw_private_dock_painted", x, z, f.land, stand=0.0)
    s["dock"] = {"end": f.at(dock_u, 2.6), "out": f.at(dock_u, -3.4), "deg": f.land}
    big = house.startswith(("kit_ranch", "kit_mobile", "oxgate_sawmill"))
    u = min(f.half - (9.6 if big else 5.8), 7.0)
    hv = min(f.depth - 9.0, 13.0)
    if house.startswith("kit_mobile"):
        u, hv = 3.0, 12.0
    x, z = f.at(u, hv)
    if house == "oxgate_sawmill_farmhouse":
        face += 3.0                                              # (square to the lot, its door is missed by the walk)
    M(s, "House", house, x, z, face)
    s["house"] = {"label": "House", "model": house, "x": x, "z": z, "yaw": face % 360.0, "enter": enter}
    paint_path(s, sq, f.at(dock_u, 3.0), f.at(u, hv - 8.0))
    if water == "shed":
        fit_model(s, sq, f, "BoatShed", "oxgate_river_boat_shed", f.land, [(u_, v_) for v_ in (8.0, 7.0, 10.0, 14.0, 18.0) for u_ in (-8.4, -9.5, -11.0, -12.5)])
    back = [(u_, v_) for v_ in (f.depth - 4.0, f.depth, f.depth + 4.0, f.depth + 8.0, 6.0) for u_ in (-11.0, 11.0, -6.0, 6.0, 0.0, -17.0, 17.0)]
    for extra, name, model in (("shed", "Shed", "kit_shed_painted"), ("garage", "Garage", "kit_garage_painted"), ("yard", "Backyard", "kit_backyard_a_painted")):
        if extra in extras:
            fit_model(s, sq, f, name, model, face, back)
    if "pier" in extras:
        stand = [corners(m["model"], m["x"], m["z"], m["deg"]) for m in s["models"] if m["stand"] is None]
        spots = [(u, v) for v in (0.5, 2.0, 3.5, 5.0, 6.5, 8.0, 10.0, 12.0, 14.0) for u in (f.half - 4.0, f.half - 7.0, 5.0, 2.0, -7.0, -f.half + 4.0)]
        for u, v in spots:
            x, z = f.at(u, v)
            shape = corners("kit_water_fishing_pier", x, z, f.land)
            walk = car_shape(*f.at(u, -8.0), f.land, 1.5, 12.0)
            if inside_square(shape, sq, 50.0) and v <= 3.5 and not any(meet(walk, q) for q in stand):
                M(s, "Pier", "kit_water_fishing_pier", x, z, f.land, stand=0.0)
                break
    if "rowboat" in extras:
        x, z = f.at(dock_u - 3.2, -3.0)
        M(s, "Rowboat", "aluminum_skiff", x, z, f.land + 90.0, stand=0.0)
    if "bench" in extras:
        x, z = f.at(dock_u + 3.0, 4.0)
        M(s, "Bench", "bench", x, z, face)
    for n, (tu, tv) in enumerate(((-f.half - 5, 12), (f.half + 5, 14), (4, f.depth + 8))):
        x, z = f.at(tu, tv)
        if abs(x - sq[0] * 100) < 44 and abs(z - sq[1] * 100) < 44:
            trees(s, 4, x - 5, z - 5, x + 5, z + 5, 7000 + i * 3 + n, 4.0)
    return s


def launch_square(e, sq, f):
    s = square(e["title"], "launch")
    s["launch"] = {"cars": e["cars"]}
    face = f.land + 180.0
    # The ramp: kit_boat_ramp is 18 materials, so it is poured here (as Tolvermill's Launch 2), 1 in 8 from the quay
    # down under the water, its head 1.2 m onto the lot.
    run, drop = 17.0, 17.0 / 8.0
    x, z = f.at(-5.0, 0.0)
    s["boxes"].append({"name": "Ramp", "x": x, "z": z, "deg": f.land % 360.0, "stand": 0.0, "boxes": [
        {"size": [4.5, 0.4, math.hypot(run, drop)], "at": [0, LOT_Y + 0.02 - drop / 2 - 0.2, 2.8 - run / 2],
         "color": CONCRETE, "pitch": -math.degrees(math.atan2(drop, run)), "name": "RampSlab"}]})
    s["ramp"] = {"top": f.at(-5.0, 4.0), "bottom": f.at(-5.0, -13.0)}
    x, z = f.at(2.0, -5.0)
    s["boxes"].append({"name": "Pier", "x": x, "z": z, "deg": f.land % 360.0, "stand": 0.0, "boxes":
                       [{"size": [2.4, 0.2, 14.0], "at": [0, 0.8, 0], "color": TIMBER, "name": "Deck"}] +
                       [{"size": [0.26, 6.2, 0.26], "at": [side, -2.2, pz], "color": TIMBER_DARK, "name": "Pile"} for side in (-1.05, 1.05) for pz in (-6.2, -1.0, 4.0)]})
    s["dock"] = {"end": f.at(2.0, 3.0), "out": f.at(2.0, -10.0), "deg": f.land}
    for k, v in enumerate((-4.0, -10.0)):
        x, z = f.at(6.0, v)
        s["boats"].append((x, z, (f.land + 180.0) % 360.0))
    x, z = f.at(f.half - 4.0, f.depth - 4.0)
    M(s, "Shelter" if sq == (-78, -78) else "Dumpsters", "kit_park_shelter_painted" if sq == (-78, -78) else "kit_dumpster_pen_painted", x, z, face)
    x, z = f.at(-f.half + 3.0, 6.0)
    sign(s, "LaunchSign", x, z, f.land, e["sign"])
    if "LOWER" in e["sign"]:                       # both festival posters, up the bank behind the sign
        for name, u, v, ad, high in (("PosterTall", -f.half + 3.0, 9.5, "base:tolvermill_fest_tall", 1.8), ("PosterWide", -f.half + 3.0, 14.0, "base:tolvermill_festival_wide", 1.0)):
            s["posters"].append((name, *f.at(u, v), f.land, ad, high))
    paint_path(s, sq, f.at(-5.0, 4.0), f.at(-5.0, 12.0), GRAVEL, 5.0)
    paint_path(s, sq, f.at(-5.0, 12.0), f.at(0.0, f.depth - 2.0), GRAVEL, 5.0)
    trees(s, 3, *around(f.at(-f.half - 4, 18), sq), 7900, 4.0)
    return s


def around(p, sq, r=5.0):
    x = max(sq[0] * 100 - 42, min(sq[0] * 100 + 42, p[0]))
    z = max(sq[1] * 100 - 42, min(sq[1] * 100 + 42, p[1]))
    return (x - r, z - r, x + r, z + r)


def corners(model, x, z, deg):
    lo, hi = O.P.model(model)["box"]
    c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x + c * a + sn * b, z - sn * a + c * b) for a, b in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]


def car_shape(x, z, deg, hw=1.0, hl=2.3):
    a = math.radians(deg)
    return [(x + math.cos(a) * u + math.sin(a) * v, z - math.sin(a) * u + math.cos(a) * v) for u, v in ((-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl))]


def inside_square(shape, sq, by=49.0):
    return all(abs(p[0] - sq[0] * 100) <= by and abs(p[1] - sq[1] * 100) <= by for p in shape)


def head_cars(s, sq, f, n, i, bays=False):
    """A lane's end: the parking above the flood bank, and a footpath down to the lot."""
    x, z = f.head
    yaw = f.land
    for k in range(n):
        px, pz = x + f.t[0] * (k - (n - 1) / 2.0) * 3.2, z + f.t[1] * (k - (n - 1) / 2.0) * 3.2
        C(s, px, pz, yaw, (i + k) % 2, i + k)
    if bays:
        M(s, "Parking", "kit_bay_rows_6_painted", x, z, yaw)
    else:
        M(s, "Mailbox", "kit_mailbox_rural", x + f.t[0] * (n * 1.8 + 1.6), z + f.t[1] * (n * 1.8 + 1.6), yaw + 180.0)
    paint_path(s, sq, (x, z), f.at(0.0, f.depth - 2.0), GRAVEL if bays else DIRT)


# ------------------------------------------------------------------ farms, the belt, the inland squares
def cell_xz(sq, u, w):
    return (sq[0] * 100.0 + u, sq[1] * 100.0 + w)


def farms():
    out = {}

    def at(sq, title):
        out[sq] = square(title, "farm")
        return out[sq]

    def m(sq, name, model, u, w, deg=0.0):
        M(out[sq], name, model, *cell_xz(sq, u, w), deg)

    def car(sq, u, w, deg, kind, colour):
        C(out[sq], *cell_xz(sq, u, w), deg, kind, colour)

    def rows(sq, u0, w0, u1, w1, colour, n):
        step = (w1 - w0) / n
        for k in range(n):
            if k % 2 == 0:
                P(out[sq], *cell_xz(sq, u0, w0 + step * k), *cell_xz(sq, u1, w0 + step * (k + 0.8)), colour)

    def orchard(sq, u0, w0, nx, nz, step=9.0, seed=1):
        for a in range(nx):
            for b in range(nz):
                x, z = cell_xz(sq, u0 + a * step, w0 + b * step)
                trees(out[sq], 1, x - 0.6, z - 0.6, x + 0.6, z + 0.6, seed + a * 17 + b, 1.0)

    # The paper's square is beside its road: the farm stands on the neighbour the road runs through.
    a = (-74, -66)          # mill_town_bridge runs at w about +0 to +5 here (z = -6598)
    s = at(a, "Mill Bridge Orchard and Farmstand")
    m(a, "Farmhouse", "kit_farmhouse_painted", -22, -30, 0)
    m(a, "Farmstand", "kit_farm_stand_painted", 6, -15, 0)
    sign(s, "StandSign", *cell_xz(a, -8, -15), 0, "MILL BRIDGE ORCHARD — FRESH APPLES,\nSWEET CORN & TOLVERMILL FLOUR", wide=5.0)
    s["posters"].append(("PosterFlour", *cell_xz(a, -13, -13.5), 0, "base:tolvermill_flour_wide", 1.0))
    P(s, *cell_xz(a, 0, -20), *cell_xz(a, 24, -10), GRAVEL)
    car(a, 15, -17, 90, 1, 0)
    car(a, 21, -17, 90, 0, 2)
    m(a, "Fence", "kit_fencerow_20_painted", -30, -14, 0)
    orchard(a, 8, 22, 4, 3, 9.0, 7410)
    a = (-78, -65)          # mill_town_bridge at w about -3
    s = at(a, "West Creek Grain Farm")
    m(a, "Farmhouse", "oxgate_sawmill_farmhouse", -28, -28, 0)
    m(a, "Barn", "oxgate_fair_barn_painted", 12, -30, 0)
    m(a, "Bin1", "oxgate_silo_painted", 38, -30, 0)
    m(a, "Gate", "kit_field_gate", -4, 16, 0)
    P(s, *cell_xz(a, -38, -20), *cell_xz(a, 34, -13), GRAVEL)
    car(a, -14, -17, 90, 1, 1)
    car(a, -6, -17, 90, 1, 3)
    rows(a, -46, 20, 46, 46, CROP, 8)
    a = (-81, -62)          # col_-5_1 runs down the west edge (x = -8050)
    s = at(a, "Old Section Homestead")
    m(a, "Farmhouse", "kit_farmhouse_painted", -22, -20, -90)
    m(a, "Crib", "kit_shed_painted", 2, -30, 0)
    m(a, "MachineShed", "kit_garage_painted", 14, -30, 0)
    m(a, "Hay", "kit_hay_bales", 24, -8, 0)
    P(s, *cell_xz(a, -38, -6), *cell_xz(a, 12, 2), GRAVEL)
    car(a, -6, -2, 90, 1, 2)
    car(a, 4, -2, 90, 0, 4)
    trees(s, 9, *cell_xz(a, -34, 10), *cell_xz(a, -28, 46), 7430, 4.0)
    rows(a, -18, 12, 46, 44, SOIL, 8)
    a = (-75, -58)
    s = at(a, "South Bridge Berry and Orchard Lot")
    m(a, "House", "kit_ranch_house_painted_c", -20, -26, 0)
    m(a, "Shed", "kit_shed_painted", 2, -30, 0)
    for k in range(3):
        m(a, "Bed%d" % (k + 1), "kit_raised_bed_painted", 12 + k * 4, -24, 0)
    m(a, "Fencerow", "kit_fencerow_grown_a", -26, 44, 0)
    orchard(a, -36, -4, 8, 4, 10.0, 7440)
    a = (-71, -55)
    s = at(a, "Hollis Ridge Grainstead")
    m(a, "House", "kit_foursquare_painted", -28, -26, 0)
    m(a, "Barn", "oxgate_fair_barn_painted", 4, -28, 0)
    m(a, "Bin1", "oxgate_silo_painted", 32, -28, 0)
    rows(a, -46, -6, 46, 46, CROP, 16)
    return out


GREENHOUSES = [(-16, -82), (-15, -82), (-16, -80), (-15, -80)]
BELT = [(-25, -81), (-22, -81), (-19, -81)]
INTAKE = (-27, -81)


def greenhouse(s, name, x, z):
    """A greenhouse poured from boxes: 14 x 8 m, pale walls, teal ridge and trim, a door's gap at the south end."""
    white, pale = "#e8ecea", "#c2e0dc"
    boxes = []
    for side in (-4.0, 4.0):
        boxes.append({"size": [0.15, 2.6, 14.0], "at": [side, 1.3, 0], "color": pale})
        boxes.append({"size": [0.22, 0.2, 14.1], "at": [side, 2.7, 0], "color": TEAL, "solid": False})
        boxes.append({"size": [4.3, 0.1, 14.0], "at": [side / 2, 3.35, 0], "color": pale, "solid": False, "yaw": 0})
    boxes.append({"size": [8.0, 2.6, 0.15], "at": [0, 1.3, -7.0], "color": white})
    for side in (-2.6, 2.6):
        boxes.append({"size": [2.8, 2.6, 0.15], "at": [side, 1.3, 7.0], "color": white})
    boxes.append({"size": [0.4, 0.3, 14.3], "at": [0, 3.55, 0], "color": TEAL, "solid": False})
    boxes.append({"size": [2.4, 0.7, 12.0], "at": [-2.3, 0.35, -0.5], "color": "#4f7e45"})
    boxes.append({"size": [2.4, 0.7, 12.0], "at": [2.3, 0.35, -0.5], "color": "#66944f"})
    s["boxes"].append({"name": name, "x": x, "z": z, "deg": 0.0, "boxes": boxes, "stand": None})


def fence(s, sq, u0, w0, u1, w1):
    n = 0
    for a in range(int((u1 - u0) // 10)):
        for w in (w0, w1):
            x, z = cell_xz(sq, u0 + 5 + 10 * a, w)
            if w == w1 and a == 1:
                M(s, "Gate", "kit_chain_link_gate", x, z, 0)
            else:
                n += 1
                M(s, "Fence%d" % n, "kit_chain_link_10", x, z, 0)
    for b in range(int((w1 - w0) // 10)):
        for u in (u0, u1):
            n += 1
            M(s, "Fence%d" % n, "kit_chain_link_10", *cell_xz(sq, u, w0 + 5 + 10 * b), 90)


def belt():
    out = {}
    for k, sq in enumerate(GREENHOUSES):
        s = out[sq] = square("Megacorp automated greenhouses", "belt")
        for n, u in enumerate((-20.0, -4.0, 12.0)):
            greenhouse(s, "Greenhouse%d" % (n + 1), *cell_xz(sq, u, -6.0))
            P(s, *cell_xz(sq, u - 1.5, 1), *cell_xz(sq, u + 1.5, 18), GRAVEL)
        for n in range(2):
            M(s, "Charger%d" % (n + 1), "kit_ev_charger", *cell_xz(sq, 26.0, -12 + 6 * n), -90)
        P(s, *cell_xz(sq, -28, 18), *cell_xz(sq, 30, 24), GRAVEL)
        fence(s, sq, -30, -20, 30, 30)
    for k, sq in enumerate(BELT):
        s = out[sq] = square("Megacorp precision crop grid", "belt")
        for n in range(14):
            P(s, *cell_xz(sq, -46, -46 + n * 6), *cell_xz(sq, 30, -42 + n * 6), CROP if n % 2 else SOIL)
        M(s, "Mast", "kit_mast_beacon", *cell_xz(sq, 36, 0), 0)
        M(s, "Culvert", "kit_ditch_culvert", *cell_xz(sq, 39, 28), 0)
        if sq == (-22, -81):
            sign(s, "BeltSign", *cell_xz(sq, 34, 36), 0, "MEGACORP AGRI-SYSTEMS —\nAUTONOMOUS ZONE — KEEP CLEAR", wide=4.6)
    sq = INTAKE
    s = out[sq] = square("Wendwater River Water Intake #1", "belt")
    s["boxes"].append({"name": "PumpHouse", "x": sq[0] * 100.0 - 6, "z": sq[1] * 100.0 + 8, "deg": 0.0, "stand": None, "boxes": [
        {"size": [9, 3.6, 7], "at": [0, 1.8, 0], "color": CONCRETE}, {"size": [9.1, 0.5, 7.1], "at": [0, 2.7, 0], "color": TEAL, "solid": False},
        {"size": [9.4, 0.3, 7.4], "at": [0, 3.75, 0], "color": "#6f7276"}, {"size": [1.2, 2.3, 0.1], "at": [2, 1.15, 3.55], "color": "#3c4650", "solid": False},
        {"size": [22, 0.7, 0.7], "at": [-15.6, 0.45, 0], "color": "#77736b"}]})
    fence(s, sq, -20, -6, 20, 24)
    sign(s, "IntakeSign", *cell_xz(sq, 10, 34), 0, "WENDWATER LABORATORIES —\nWATER INTAKE #1 — LICENSED DRAW", wide=4.8)
    P(s, *cell_xz(sq, -48, 6), *cell_xz(sq, -20, 10), DIRT)
    P(s, *cell_xz(sq, -8, 24), *cell_xz(sq, 0, 46), GRAVEL)
    return out


PONDS = [(-39, -89), (-55, -88), (-76, -89), (-41, -72), (-22, -69), (-19, -56), (-88, -39)]
MILE = [(-89, -96), (-75, -96), (-54, -96), (-38, -96), (-23, -96),
        (-37, -64), (-23, -64), (-9, -64), (-56, -48), (-72, -48), (-89, -48),
        (-89, -32), (-72, -32), (-56, -32), (-41, -32), (-88, -16), (-72, -16)]
KITS = ["kit_ranch_house_painted", "kit_cape_cod_painted", "kit_bungalow_painted_b", "kit_gable_cottage_painted", "kit_mobile_home_painted",
        "oxgate_sawmill_cabin", "kit_ranch_house_painted_b", "kit_cape_cod_painted_c", "kit_bungalow_painted", "kit_gable_cottage_painted_c"]


def inland():
    out = {}
    for k, sq in enumerate(PONDS):                              # cabins without a pond: the land stands 15 to 46 m up
        s = out[sq] = square("Wend County: cabins in the woods", "cabins")
        M(s, "Cabin1", "oxgate_sawmill_cabin", *cell_xz(sq, -16, -6), 0)
        if k % 2 == 0:
            M(s, "Cabin2", "kit_gable_cottage_painted_b" if k % 4 else "kit_bungalow_painted_c", *cell_xz(sq, 18, -4), 0)
        M(s, "Shed", "kit_shed_painted", *cell_xz(sq, 2, -20), 0)
        paint_path(s, sq, cell_xz(sq, -16, 6), cell_xz(sq, 30, 30))
        for n, (u, w) in enumerate(((-34, -28), (30, -30), (-28, 30), (20, 32))):
            trees(s, 9, *cell_xz(sq, u - 12, w - 10), *cell_xz(sq, u + 12, w + 10), 7600 + k * 5 + n, 5.0)
    roads = ways_near()
    for k, sq in enumerate(MILE):
        s = out[sq] = square("Wend County: a house on the mile road", "mile")
        north = roads(sq) < sq[1] * 100.0                       # which edge the mile road runs along
        e = -1.0 if north else 1.0
        face = 180.0 if north else 0.0
        homes = 1 + (k % 3 == 0)
        for n in range(homes):
            u = (-22.0 if n == 0 else 20.0) if homes == 2 else -4.0
            M(s, "House%d" % (n + 1), KITS[(k * 2 + n) % len(KITS)], *cell_xz(sq, u, e * 14.0), face)
            P(s, *cell_xz(sq, u + 10.5, e * 47), *cell_xz(sq, u + 15.5, e * 14), GRAVEL)
            C(s, *cell_xz(sq, u + 13.0, e * 24.0), face, (k + n) % 2, k + n)
            M(s, "Mailbox%d" % (n + 1), "kit_mailbox_rural", *cell_xz(sq, u + 9.0, e * 39.0), face)
        M(s, "Shed", "kit_shed_painted", *cell_xz(sq, -2.0 if homes == 2 else 20.0, -e * 8.0), face)
        for n, (u, w) in enumerate(((-30, -26), (24, -30))):
            trees(s, 8, *cell_xz(sq, u - 14, e * w - 10), *cell_xz(sq, u + 14, e * w + 10), 7700 + k * 5 + n, 5.0)
    return out


def ways_near():
    ways = json.load(open(MAP, encoding="utf-8"))["ways"]

    def z_of_road(sq):
        cx, cz = sq[0] * 100.0, sq[1] * 100.0
        for w in ways:
            if w.get("kind") != "country" or not w["name"].startswith("row_"):
                continue
            for a, b in zip(w["run"], w["run"][1:]):
                if min(a[0], b[0]) <= cx <= max(a[0], b[0]) and abs(a[1] - cz) <= 60.0:
                    return a[1]
        raise ValueError("no mile road by %s" % (sq,))

    return z_of_road


# ------------------------------------------------------------------ the whole layer
def build():
    S = {}
    for i, (e, sq, f) in enumerate(places()):
        if isinstance(e, dict):
            s = launch_square(e, sq, f)
            head_cars(s, sq, f, min(e["cars"], 4), i, bays=True)
        else:
            s = home_square(i, e, sq, f)
            if e[8]:
                end = square_of(*f.head)
                if end == sq:
                    head_cars(s, sq, f, min(e[7], 2), i)
                else:
                    S[end] = square("Wend County: the drive to a homestead", "drive")
                    head_cars(S[end], end, f, min(e[7], 2), i)
                    paint_path(s, sq, f.head, f.at(0.0, f.depth - 2.0))
        S[sq] = s
    for part in (farms(), belt(), inland()):
        clash = set(part) & set(S)
        assert not clash, "two things on %s" % clash
        S.update(part)
    for sq, s in S.items():
        for model, x, z, deg in [(m["model"], m["x"], m["z"], m["deg"]) for m in s["models"] if m["model"] in ENTERABLE]:
            pass
    return S


def walk_in(s):
    """The house a homestead's door opens into: at least three things inside it, each walked up to from outside."""
    h = s.get("house")
    if not h or not h["enter"]:
        return ""
    if h["model"] not in O.ROOMS:
        pts = [p for t in O.P.shadow(O.P.model(h["model"])["solid"], 0.3, 1.75) for p in t]
        O.ROOMS[h["model"]] = (min(p[0] for p in pts) + 0.6, min(p[1] for p in pts) + 0.6, max(p[0] for p in pts) - 0.6, max(p[1] for p in pts) - 0.6)
    sq = s["sq"]
    b = {"model": h["model"], "x": round(h["x"] - sq[0] * 100.0, 3), "z": round(h["z"] - sq[1] * 100.0, 3), "yaw": h["yaw"], "label": "House",
         "props": INSIDE[:3] if BREAK == "door" else INSIDE}
    others = [[(x - sq[0] * 100.0, z - sq[1] * 100.0) for x, z in corners(m["model"], m["x"], m["z"], m["deg"])] for m in s["models"] if m["name"] != "House"]
    if BREAK == "door":
        lo, hi = O.P.model(h["model"])["box"]
        others = [O.rect(b["x"] - 12, b["z"] - 12, b["x"] + 12, b["z"] + 12)]
    _floor[0] = floor_of(h["model"])
    O.solid = _raised
    O._cache.clear()
    try:
        return furnished(s, sq, b, others)
    finally:
        O.solid = _solid
        O._cache.clear()


def furnished(s, sq, b, others):
    got = O.furnish(b, others)
    if got is None:
        return "no door to walk in by, or no room for three things"
    placed, boxes = got
    if len(placed) < 3:
        return "%d things inside, 3 are needed" % len(placed)
    _, box, free, room = O.bare(b)
    free = free - O.flat_near(others, O.BODY, box, O.GRID) - O.flat_near(boxes, O.BODY + 0.05, box, O.GRID)
    seen = O.flood(free, O.rim_of(free, box))
    inside = seen.keys() & room
    for thing, x, z, yaw in placed:
        s["things"].append((thing, x, z, yaw, _floor[0]))
    for bx in boxes:
        near = [q for q in inside if 0.4 < O.P.apart((q[0] * O.GRID, q[1] * O.GRID), bx) < 0.9]
        if near:
            s["walks"].append([[round(sq[0] * 100 + p[0], 2), round(sq[1] * 100 + p[1], 2)] for p in O.way_to(seen, min(near))])
    return "" if len(s["walks"]) >= 3 else "%d of 3 things can be walked up to" % len(s["walks"])


# ------------------------------------------------------------------ earthworks and lanes (tools/make_region.py)
def channel_runs():
    """The Wend's middle, dredged: every run of it away from the mill and short of the ring."""
    runs, run = [], []
    for a, b in zip(river(), river()[1:]):
        for k in range(4):
            p = (a[0] + (b[0] - a[0]) * k / 4.0, a[1] + (b[1] - a[1]) * k / 4.0)
            keep = math.dist(p, MILL) > (320.0 if p[0] < MILL[0] else 170.0) and p[0] < CHANNEL_END
            if keep:
                run.append(p)
            elif len(run) > 1:
                runs.append(run)
                run = []
            else:
                run = []
    if len(run) > 1:
        runs.append(run)
    return runs


def band(run, half):
    left, right = [], []
    for i, p in enumerate(run):
        a, b = run[max(0, i - 1)], run[min(len(run) - 1, i + 1)]
        d = math.dist(a, b) or 1.0
        n = ((b[1] - a[1]) / d * half, -(b[0] - a[0]) / d * half)
        left.append([round(p[0] + n[0], 2), round(p[1] + n[1], 2)])
        right.append([round(p[0] - n[0], 2), round(p[1] - n[1], 2)])
    return left + right[::-1]


def near_ways(line, ways, within=75.0):
    names = []
    for w in ways:
        for a, b in zip(w["run"], w["run"][1:]):
            if any(O_seg((x, z), a, b) < within for x, z in line) or any(O_seg((a[0] + (b[0] - a[0]) * k / 8.0, a[1] + (b[1] - a[1]) * k / 8.0), line[i - 1], line[i]) < within
                                                                          for k in range(9) for i in range(len(line))):
                names.append(w["name"])
                break
    return names


def O_seg(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dz * dz
    t = 0.0 if length == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / length))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)


def close_ways(line, ways):
    box = (min(p[0] for p in line) - 200, min(p[1] for p in line) - 200, max(p[0] for p in line) + 200, max(p[1] for p in line) + 200)
    some = [w for w in ways if any(box[0] <= q[0] <= box[2] and box[1] <= q[1] <= box[3] for q in w["run"])]
    return near_ways(line, some)


def lanes(ways, heights=None):
    """The gravel lanes to the launches and homesteads a road can reach: straight from one of the road's own places
    on the land to the lane's head, on dry ground, off every taken square, clear of every other way, under 750 m."""
    taken = (set(all_squares()) | {tuple(c["at"]) for c in mapped()["cells"]}) - set(drives())
    out = []
    for e, sq, f in places():
        road = e["lane"] if isinstance(e, dict) else e[8]
        if not road or sq in {at for at, _, _ in LANES}:
            continue
        end, best = f.head, None
        for w in ways:
            if w["name"] != road:
                continue
            run = w["run"]
            for k, q in enumerate(run):
                if len(q) > 2:                                        # (a place on the land, not on a deck or its climb)
                    continue
                q = (q[0], q[1])
                length = math.dist(q, end)
                if length > 750.0 or length < 20.0 or (best and length >= best[0]):
                    continue
                other = run[k - 1] if k else run[k + 1]
                d = ((end[0] - q[0]) / length, (end[1] - q[1]) / length)
                e2 = (other[0] - q[0], other[1] - q[1])
                if abs(d[0] * e2[0] + d[1] * e2[1]) / math.hypot(*e2) > math.cos(math.radians(52)):
                    continue
                steps = int(length / 5) + 1
                pts = [(q[0] + (end[0] - q[0]) * i / steps, q[1] + (end[1] - q[1]) * i / steps) for i in range(steps + 1)]
                if any(land(*p) < 0.8 or (land(*p) < 2.1 and water_near(*p)) for p in pts):
                    continue
                if ({square_of(*p) for p in pts} - {sq, square_of(*q)}) & taken:
                    continue
                if any(math.dist(p, r[:2]) < 22 for o in ways + out if o["name"] != w["name"] for r in o["run"] for p in pts[::2] if abs(r[0] - p[0]) < 22):
                    continue
                best = (length, q)
        assert best, "no lane can be laid to %s from %s" % (sq, road)
        length, a = best
        n = max(1, int(math.ceil(length / 60.0)))
        out.append(lane_way(sq, [a, end]))
    for sq, road, pts in LANES:
        assert any(w["name"] == road and any(math.dist(q[:2], pts[0]) < 0.15 for q in w["run"]) for w in ways + out), "%s has no place at %s for the lane to %s" % (road, pts[0], sq)
        out.append(lane_way(sq, pts))
    return out


def eased(pts):
    """A bend of more than 18 degrees is taken in steps of 19 or less, its places 20 m or more apart."""
    out = [pts[0]]
    for i, (a, v, b) in enumerate(zip(pts, pts[1:], pts[2:])):
        la, lb = math.dist(a, v), math.dist(v, b)
        turn = abs((math.degrees(math.atan2(b[1] - v[1], b[0] - v[0]) - math.atan2(v[1] - a[1], v[0] - a[0])) + 180.0) % 360.0 - 180.0)
        if turn <= 18.0:
            out.append(v)
            continue
        ra, rb = max(10.0, la - 25.0) if i == 0 else la / 2, lb if i == len(pts) - 3 else lb / 2      # a leg between two bends is shared
        d = min(50.0, ra, rb)          # (the first 25 m stay straight: a lane leaves its road as it was laid)
        da, db = (ra if i and ra - d < 20.0 else d), (rb if rb - d < 20.0 else d)
        n = int(math.ceil(turn / 19.0))
        p, q = (v[0] + (a[0] - v[0]) * da / la, v[1] + (a[1] - v[1]) * da / la), (v[0] + (b[0] - v[0]) * db / lb, v[1] + (b[1] - v[1]) * db / lb)
        curve = [tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * v[i] + t * t * q[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]
        out += [c for c in curve if math.dist(c, out[-1]) > 0.1]
    return out + ([pts[-1]] if math.dist(pts[-1], out[-1]) > 0.1 else [])


def lane_way(sq, pts):
    pts = eased(pts)
    run = [[round(pts[0][0], 1), round(pts[0][1], 1)]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.dist(a, b) / 60.0)))
        run += [[round(a[0] + (b[0] - a[0]) * k / n, 1), round(a[1] + (b[1] - a[1]) * k / n, 1)] for k in range(1, n + 1)]
    return {"name": "wend_lane_%d_%d" % (-sq[0], -sq[1]), "kind": "dirt_track", "run": run, "lanes": 2, "speed": 8, "rank": 1}


def drives():
    """The squares that hold only a homestead's parking and drive: the lane ends there, not on the house's own."""
    return [square_of(*pts[-1]) for sq, _, pts in LANES if square_of(*pts[-1]) != sq]


def lane_faults(S):
    """Every homestead with a road has its lane, to its cars and mailbox; a lane is on dry ground, off other
    people's squares, and runs into no building."""
    bad = []
    built = {w["name"]: w for w in lanes([w for w in mapped()["ways"] if not w["name"].startswith("wend_lane_")])}
    taken = {tuple(c["at"]) for c in mapped()["cells"] if not str(c["block"]).startswith("base:nw_rural_")}
    shapes = [corners(m["model"], m["x"], m["z"], m["deg"]) for s in S.values() for m in s["models"] if m["model"] not in SMALL]
    for e, sq, f in places():
        if isinstance(e, dict) or not e[8]:
            continue
        name = "wend_lane_%d_%d" % (-sq[0], -sq[1])
        run = [list(p) for p in built[name]["run"]]
        if BREAK == "lane" and sq == LANES[0][0]:
            run[len(run) // 2] = list(nearest(*run[len(run) // 2])[1])
        if math.dist(run[-1], f.head) > 0.3:
            bad.append("%s does not end at its homestead's parking" % name)
        end = S.get(square_of(*f.head))
        if end is None or not end["cars"] or not any(m["name"] == "Mailbox" for m in end["models"]):
            bad.append("%s: no cars or no mailbox at the lane's end" % name)
        said = set()
        for a, b in zip(run, run[1:]):
            for k in range(int(math.dist(a, b) / 2.0) + 1):
                t = k * 2.0 / max(0.1, math.dist(a, b))
                x, z = a[0] + (b[0] - a[0]) * min(1.0, t), a[1] + (b[1] - a[1]) * min(1.0, t)
                if land(x, z) < 0.8 or (land(x, z) < 2.1 and water_near(x, z)):
                    said.add("%s is on wet ground" % name)
                if square_of(x, z) in taken and math.dist((x, z), run[0]) > 75.0:
                    said.add("%s crosses %s, which is taken" % (name, square_of(x, z)))
                box = [(x - 2, z - 2), (x + 2, z - 2), (x + 2, z + 2), (x - 2, z + 2)]
                if any(abs(q[0][0] - x) < 60 and abs(q[0][1] - z) < 60 and meet(box, q) for q in shapes):
                    said.add("%s runs into a building" % name)
        bad += sorted(said)
    return bad


def earthworks(ways):
    """The dredged channel, then each lot's basin and quay (tools/make_region.py)."""
    out = []
    for k, run in enumerate(channel_runs()):
        piece, at = [], 0
        while at < len(run) - 1:
            part = run[at:at + 31]                          # about 750 m, each lapping the next
            line = band(part, CHANNEL_HALF)
            out.append({"name": "nw_wend_channel_%d" % (len(out) + 1), "kind": "works", "ways": close_ways(line, ways), "face": 6.0, "bare": True,
                        "levels": [{"how": "cut", "y": BASIN_BED, "line": line}], "ramps": []})
            at += 27
    for e, sq, f in places():
        name = "nw_wend_lot_%d_%d" % (-sq[0], -sq[1])
        basin = [f.at(-13.0, 1.0), f.at(13.0, 1.0), f.at(13.0, -f.d0 + CHANNEL_HALF - 10.0), f.at(-13.0, -f.d0 + CHANNEL_HALF - 10.0)]
        quay = [f.at(-f.half - 1.0, -2.0), f.at(f.half + 1.0, -2.0), f.at(f.half + 1.0, f.depth + 1.0), f.at(-f.half - 1.0, f.depth + 1.0)]
        line = [[round(x, 2), round(z, 2)] for x, z in basin]
        lot = [[round(x, 2), round(z, 2)] for x, z in quay]
        out.append({"name": name + "_basin", "kind": "works", "ways": close_ways(line, ways), "face": 6.0, "bare": True,
                    "levels": [{"how": "cut", "y": BASIN_BED, "line": line}], "ramps": []})
        out.append({"name": name, "kind": "works", "ways": close_ways(lot, ways), "face": 3.0, "bare": True,
                    "levels": [{"how": "set", "y": LOT_Y, "line": lot}], "ramps": []})
    return out


# ------------------------------------------------------------------ writing
def name_of(sq):
    return "nw_rural_%d_%d" % (-sq[0], -sq[1])


def cells():
    """The map's cells for these squares."""
    return [{"at": list(sq), "block": "base:" + name_of(sq)} for sq in all_squares() if os.path.exists(os.path.join(BLOCKS, name_of(sq) + ".tscn"))]


def all_squares():
    return sorted({sq for _, sq, _ in places()} | set(drives()) | set(farms()) | set(belt()) | set(PONDS) | set(MILE))


def scene(sq, s):
    cx, cz = sq[0] * 100.0, sq[1] * 100.0
    used = sorted({m["model"] for m in s["models"]})
    o = ['[gd_scene format=3]', '']
    o += ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (f, f) for f in ("block", "paint", "spawn", "bits", "stand_at") + (("poster",) if s["posters"] else ())]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in used]
    scatter = []
    for count, a, seed, gap in s["trees"]:
        scatter.append({"kind": "tree", "count": count, "area": [round(a[0] - cx, 1), round(a[1] - cz, 1), round(a[2] - cx, 1), round(a[3] - cz, 1)],
                        "gap": gap, "seed": seed, "height": [3, 5] if count == 1 else [7, 12], "clear": [],
                        "models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]})
    o += ['', '[node name="%s" type="Node3D"]' % name_of(sq), 'script = ExtResource("block")', 'title = "%s"' % s["title"], 'ground_color = %s' % GRASS,
          'level = false', 'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter}),
          'metadata/_about = "Wend County, Layer 3. Written by tools/make_nw_river_and_rural.py: do not edit by hand."', '',
          '[node name="Paint" type="Node3D" parent="."]', '']
    for n, (x0, z0, x1, z1, colour) in enumerate(s["paint"]):
        x0, x1 = max(-50.0, x0 - cx), min(50.0, x1 - cx)
        z0, z1 = max(-50.0, z0 - cz), min(50.0, z1 - cz)
        o += ['[node name="P%d" type="Node3D" parent="Paint"]' % (n + 1), O_xf((x0 + x1) / 2, 0, (z0 + z1) / 2, 0),
              'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(x1 - x0), num(z1 - z0)), 'color = %s' % colour, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for m in s["models"]:
        parent, place = "Buildings", O_xf(m["x"] - cx, 0, m["z"] - cz, m["deg"])
        if m["stand"] is not None:
            o += ['[node name="At%s" type="Node3D" parent="Buildings"]' % m["name"], place, 'script = ExtResource("stand_at")', 'height = %s' % num(m["stand"]), 'metadata/pad = false', '']
            parent, place = "Buildings/At" + m["name"], O_xf(0, 0, 0, 0)
        o += ['[node name="%s" parent="%s" instance=ExtResource("%s")]' % (m["name"], parent, m["model"]), place]
        if m["model"] in SMALL or m["stand"] is not None:
            o += ['metadata/pad = false', '']
        else:
            o += ['metadata/pad = "%s"' % m["name"].lower(), 'metadata/height = %s' % num(O.P.model(m["model"])["box"][1][1]), 'metadata/walk_in = true', '']
    o += ['[node name="Bits" type="Node3D" parent="."]', '']
    for b in s["boxes"]:
        parent, place = "Bits", O_xf(b["x"] - cx, 0, b["z"] - cz, b["deg"])
        if b["stand"] is not None:
            o += ['[node name="At%s" type="Node3D" parent="Bits"]' % b["name"], place, 'script = ExtResource("stand_at")', 'height = %s' % num(b["stand"]), 'metadata/pad = false', '']
            parent, place = "Bits/At" + b["name"], O_xf(0, 0, 0, 0)
        o += ['[node name="%s" type="Node3D" parent="%s"]' % (b["name"], parent), place, 'script = ExtResource("bits")',
              'boxes = %s' % json.dumps(b["boxes"]), 'metadata/pad = false', '']
    for w in s["signs"]:
        board = w["name"][:-5]
        where = "Bits/" + ("At%s/%s" % (board, board) if w["stand"] is not None else board)
        longest = max(len(line) for line in w["text"].split("\n"))
        o += ['[node name="%s" type="Label3D" parent="%s"]' % (w["name"], where), O_xf(0, 1.7, -0.02, 0),
              'pixel_size = %s' % num(min(0.006, (w["wide"] - 0.2) / (longest * 18.0))), 'shaded = true', 'double_sided = false',
              'modulate = Color(0.12, 0.11, 0.1, 1)', 'outline_size = 0', 'font_size = 32', 'text = %s' % json.dumps(w["text"], ensure_ascii=False), 'metadata/pad = false', '']
    for n, x, z, deg, ad, high in s["posters"]:
        o += T.poster_node(n, "Bits", O_xf(x - cx, 0, z - cz, deg), "poster", ad, high)
    if s["cars"]:
        o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
        for n, (x, z, deg, thing, colour) in enumerate(s["cars"]):
            o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), O_xf(x - cx, 0.3, z - cz, deg), 'script = ExtResource("spawn")',
                  'thing = "%s"' % thing, 'use_color = true', 'color = %s' % colour, '']
    if s["boats"]:
        o += ['[node name="Boats" type="Node3D" parent="."]', '']
        for n, (x, z, deg) in enumerate(s["boats"]):
            o += ['[node name="Berth%d" type="Node3D" parent="Boats"]' % (n + 1), O_xf(x - cx, 0.4, z - cz, deg), 'script = ExtResource("spawn")', 'thing = "base:motorboat"', '']
    if s["things"]:
        o += ['[node name="Things" type="Node3D" parent="."]', '']
        for n, (thing, x, z, yaw, floor) in enumerate(s["things"]):
            o += ['[node name="Thing%d" type="Node3D" parent="Things"]' % (n + 1), O_xf(x, floor + O.PROP_HIGH[thing] / 2, z, yaw), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    return "\n".join(o)


def O_xf(x, y, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (num(c), num(s), num(-s), num(c), num(x), num(y), num(z))


# ------------------------------------------------------------------ the checks
def meet(p, q):
    for shape in (p, q):
        for a, b in zip(shape, shape[1:] + shape[:1]):
            nx, nz = b[1] - a[1], a[0] - b[0]
            length = math.hypot(nx, nz) or 1.0
            u, v = [(x * nx + z * nz) / length for x, z in p], [(x * nx + z * nz) / length for x, z in q]
            if max(u) < min(v) + 0.1 or max(v) < min(u) + 0.1:
                return False
    return True


def check(S):
    bad = []
    some = next(sq for sq, s in sorted(S.items()) if s["kind"] == "mile")
    if BREAK == "mats":
        M(S[some], "Stray", "kit_gambrel_barn", *cell_xz(some, 30, 30))
    if BREAK == "cars":
        for n in range(4):
            C(S[some], *cell_xz(some, -30 + n * 6, 0), 90, 0, n)
    if BREAK == "road":
        M(S[some], "Stray", "kit_shed_painted", *cell_xz(some, 0, -48 if ways_near()(some) < some[1] * 100 else 48))
    home = next((sq, s) for sq, s in sorted(S.items()) if s["kind"] == "home")
    if BREAK == "wet":
        x, z = home[1]["dock"]["out"]
        M(home[1], "Stray", "kit_shed_painted", x, z)
    if BREAK == "words":
        sign(S[some], "Stray", *cell_xz(some, 0, 0), 0, "DAIRY CAR PARK")
    if BREAK == "ponds":
        S.pop(PONDS[0])
    taken = {tuple(c["at"]): c["block"] for c in json.load(open(MAP, encoding="utf-8"))["cells"] if not str(c["block"]).startswith("base:nw_rural_")}
    ways = [(w["name"], a, b) for w in json.load(open(MAP, encoding="utf-8"))["ways"] if w.get("kind") != "dirt_track" for a, b in zip(w["run"], w["run"][1:])]
    homes, launches, models = 0, 0, {}
    if len(S) != len(all_squares()):
        bad.append("%d squares, %d are listed" % (len(S), len(all_squares())))
    enter_up = enter_down = 0
    for sq, s in sorted(S.items()):
        s["sq"] = sq
        who = name_of(sq)
        if sq in taken:
            bad.append("%s already has %s" % (sq, taken[sq]))
        limit = CARS_LAUNCH if s["kind"] == "launch" else CARS_RURAL
        if len(s["cars"]) > limit:
            bad.append("%s has %d parked cars, %d at most" % (who, len(s["cars"]), limit))
        if len(s["paint"]) > 40:
            bad.append("%s has %d paint rectangles" % (who, len(s["paint"])))
        homes += s["kind"] == "home"
        launches += s["kind"] == "launch"
        lot = next((f for _, at, f in places() if at == sq), None)
        shapes = []
        for m in s["models"]:
            model = m["model"]
            models[model] = models.get(model, 0) + 1
            raw = O.P.model(model)
            if model not in SMALL:
                got = O.material_faults(model)
                doc_bad = [g for g in got if "no far" in g and model not in ("kit_dumpster_pen_painted", "kit_bay_rows_6_painted")]
                # one painted sheet, with glass or a door or wall of its own beside it at most
                doc_bad += [g for g in got if "materials" in g]
                bad += ["%s: %s" % (who, g) for g in doc_bad]
            lo, hi = raw["box"]
            c, sn = math.cos(math.radians(m["deg"])), math.sin(math.radians(m["deg"]))
            shape = [(m["x"] + c * a + sn * b, m["z"] - sn * a + c * b) for a, b in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]
            if any(abs(p[0] - sq[0] * 100) > 50.5 or abs(p[1] - sq[1] * 100) > 50.5 for p in shape):
                bad.append("%s: %s (%s) reaches past its square" % (who, m["name"], model))
            if model not in SMALL and m["stand"] is None:
                for road, a, b in ways:
                    if abs(a[0] - sq[0] * 100) < 400 and abs(a[1] - sq[1] * 100) < 400 and min(O_seg(p, a, b) for p in shape) < 6.0:
                        bad.append("%s: %s is within 6 m of %s" % (who, m["name"], road))
                        break
                if lot is not None:
                    for x, z in shape:
                        v = (x - lot.p[0]) * lot.n[0] + (z - lot.p[1]) * lot.n[1] - lot.d0
                        if v < -0.6:
                            bad.append("%s: %s stands out over the water by %.1f m" % (who, m["name"], -v))
                            break
                for other, q, om in shapes:
                    if om not in SMALL and meet(shape, q):
                        bad.append("%s: %s overlaps %s" % (who, m["name"], other))
                shapes.append((m["name"], shape, model))
        for x, z, deg, *_ in s["cars"]:
            a = math.radians(deg)
            car = [(x + math.cos(a) * u + math.sin(a) * v, z - math.sin(a) * u + math.cos(a) * v) for u, v in ((-1, -2.3), (1, -2.3), (1, 2.3), (-1, 2.3))]
            bad += ["%s: a car is in %s" % (who, n) for n, q, om in shapes if om != "kit_bay_rows_6_painted" and meet(car, q)]
        for w in s["signs"]:
            bad += ['%s: a sign says "%s"' % (who, word) for word in BAD_WORDS if word in w["text"].lower().replace("\n", " ").replace(",", " ").replace(".", " ").split()
                    or (" " in word and word in w["text"].lower())]
            if s["kind"] == "cabins" and any(k in w["text"].lower() for k in ("pond", "lake", "water", "dock")):
                bad.append("%s names water where there is none" % who)
        if "dock" in s:
            deck = 0.9 if s["kind"] == "launch" else 0.85
            if BREAK == "deck":
                deck += 0.5
            if deck > 1.0:
                bad.append("%s: a dock's deck is %.2f m over the water" % (who, deck))
        err = walk_in(s)
        if err:
            bad.append("%s: %s" % (who, err))
        elif s.get("house", {}).get("enter"):
            if sq[1] <= -70:
                enter_up += 1
            else:
                enter_down += 1
    if homes != 30 or launches != 2:
        bad.append("%d homesteads and %d launches, 30 and 2 are wanted" % (homes, launches))
    if BREAK == "door":
        enter_up = enter_down = 0
    if enter_up < 5 or enter_down < 6:
        bad.append("%d upper and %d lower homesteads can be walked into, 5 and 6 are wanted" % (enter_up, enter_down))
    bad += lane_faults(S)
    for line in bad[:40]:
        print("  " + line)
    tally = "%d squares, %d homesteads, %d launches, %d models of %d kinds, %d parked cars, %d+%d homes to walk into" % (
        len(S), homes, launches, sum(models.values()), len(models), sum(len(s["cars"]) for s in S.values()), enter_up, enter_down)
    print("NW_RURAL: %s (%s%s)" % ("FAIL" if bad else "PASS", tally, ", %d faults, the first: %s" % (len(bad), bad[0]) if bad else ""))
    return not bad


def routes(S):
    out = {}
    for sq, s in sorted(S.items()):
        r = {"at": list(sq), "kind": s["kind"], "buildings": [m["name"] for m in s["models"] if m["model"] not in SMALL]}
        for k in ("walks",):
            if s[k]:
                r[k] = s[k]
        for k in ("dock", "ramp"):
            if k in s:
                r[k] = {n: ([round(v[0], 2), round(v[1], 2)] if isinstance(v, tuple) else round(v, 2)) for n, v in s[k].items()}
        out[name_of(sq)] = r
    return "{\n" + ",\n".join("%s: %s" % (json.dumps(n), json.dumps(r, separators=(",", ":"))) for n, r in out.items()) + "\n}\n"


def main():
    S = build()
    for sq, s in S.items():
        s["sq"] = sq
    ok = check(S)
    if CHECK_ONLY:
        sys.exit(0 if ok else 1)
    if not ok:
        print("nothing is written")
        sys.exit(1)
    # (check() has put the things inside the houses into each square)
    for sq, s in S.items():
        open(os.path.join(BLOCKS, name_of(sq) + ".tscn"), "w", encoding="utf-8", newline="\n").write(scene(sq, s))
    open(ROUTES, "w", encoding="utf-8", newline="\n").write(routes(S))
    text = open(SECTIONS, encoding="utf-8").read()
    have = set(json.loads(text)["carry_ways"])
    laid = {at for at, _, _ in LANES}                        # (a hand-laid lane enters only the square it ends in)
    lane_squares = [at for e, at, _ in places() if (e["lane"] if isinstance(e, dict) else e[8]) and at not in laid] + [square_of(*pts[-1]) for _, _, pts in LANES] + [(-74, -66), (-78, -65)]
    new = ["base:" + name_of(sq) for sq in sorted(set(lane_squares)) if "base:" + name_of(sq) not in have]
    if new:
        at = text.index("]", text.index('"carry_ways": ['))
        text = text[:at].rstrip() + ",\n    " + ",\n    ".join(json.dumps(n) for n in new) + text[at:]
        open(SECTIONS, "w", encoding="utf-8", newline="\n").write(text)


if __name__ == "__main__":
    main()
