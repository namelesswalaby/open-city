#!/usr/bin/env python3
"""NAM-92. Regenerate from .test/glb, falling back to the saved model table.
Use --check to audit lots.json or --break=road etc. to test without writing.
"""
import argparse
import json
import struct
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
import make_west_ox as ground
import check_earth as earth

try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError:
    # On the planning Mac HOME is a scratch directory, hiding user site packages.
    import os
    import pwd
    home = Path(pwd.getpwuid(os.getuid()).pw_dir)
    sys.path.append(str(home / "Library/Python" / f"{sys.version_info.major}.{sys.version_info.minor}" / "lib/python/site-packages"))
    from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "docs/towns/west_ox"
DIR = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
INK = "#1a3240"
COLORS = {
    "Homes": "#a35c42", "Main Street": "#d78a23", "Trailer court": "#257e79",
    "Church hall": "#903e71", "Toad Hop": "#924f32", "Homesteads": "#945121",
    "FOB Toadhop": "#405877", "Perimeter": "#253445", "Checkpoint": "#c44938",
    "Yard / utility": "#6a6556", "Road": "#fffef8", "Levee": "#909b55", "Slough": "#72b2bb"
}


REGION = json.loads(Path(ground.MAP).read_text())
LOOKS = json.loads((Path(ground.MAP).parents[1] / "ways/ways_look.json").read_text())


def road_half(way):
    # core/ways.gd: width at load, then outside() on each side.
    style = way.get("look", way["kind"])
    if isinstance(style, list):
        # One bridge look covers the entire run, including the land approach.
        patch, = style
        x, z, radius = patch["within"]
        if any((a-x)**2 + (b-z)**2 > radius**2 for a, b, *_ in way["run"]):
            raise ValueError("Partial road look needs separate reservations")
        style = patch["name"]
    look = LOOKS[style]
    kerb = look.get("kerb") or {}
    width = way["lanes"]*3.5 + way.get("median", 0) + 2*way.get("parking", 0)
    return width/2 + look.get("shoulder", 1) + (kerb.get("width", .3) + kerb.get("pavement", 0) if kerb else 0)


def ground_plan():
    roads = {}
    for a, b in ground.STREETS:
        run = [(100*i-50, 100*j-50) for i, j in (a, b)]
        axis = 0 if a[0] == b[0] else 1
        # square.gd draws to LOT (39 m from a 100 m block's centre).
        roads["xz"[axis] + str(run[0][axis])] = (REGION["cell_size"]/2 - 39, run)
    for way in REGION["ways"]:
        if way["name"].startswith("west_ox_") and way["kind"] != "levee_trail":
            roads[way["name"]] = road_half(way), [p[:2] for p in way["run"]]
    wet = [line for s in ground.SLOUGHS for line in [s["line"], *ground.pools(s)]]
    return roads, wet


ROADS, WET = ground_plan()
BANK = ground.CREST_HALF + ground.LEVEE_FACE


GLB = Path(__file__).resolve().parents[1] / ".test/glb"
MODELS = {}
# Reserve a full-width landing beyond steps and overhangs, including off-centre doors.
ENTRANCES = {
    "Corner market", "Boarded storefront", "Dive bar", "Laundromat", "Low Bank Market",
    "Bait and pawn", "Slough Tackle", "Auto repair garage", "Diner", "Hardware store",
    "Bend Church Hall", "Duplex", "Shotgun house", "Lean-to", "Double-wide", "Single-wide",
    "Shuttered house", "Bottoms house", "Roadside stand", "Ranch", "Farmhouse", "Pole barn",
    "Corn crib", "Seed shed", "East gate", "Barracks", "Command post", "Washhouse",
    "Motor pool", "Warehouse", "Duty hut", "Bridge gatehouse", "Comms",
}


def measure(data):
    """These exports bake transforms. Include every primitive, even collision and wires."""
    magic, version, length, size, chunk = struct.unpack_from("<4sIII4s", data)
    if (magic, version, length, chunk) != (b"glTF", 2, len(data), b"JSON"):
        raise ValueError("Expected a GLB 2.0 file")
    doc = json.loads(data[20:20+size])
    if any(set(node) & {"matrix", "translation", "rotation", "scale"} for node in doc["nodes"]):
        raise ValueError("Expected baked mesh transforms")
    positions = [doc["accessors"][p["attributes"]["POSITION"]]
                 for mesh in doc["meshes"] for p in mesh["primitives"]]
    low = [min(a["min"][i] for a in positions) for i in (0, 2)]
    high = [max(a["max"][i] for a in positions) for i in (0, 2)]
    return dict(size=[round(b-a, 6) for a, b in zip(low, high)],
                center=[round((b+a)/2, 6) for a, b in zip(low, high)])


@lru_cache(None)
def built_model(name):
    return measure((GLB / (name + ".glb")).read_bytes())


def footprint(kind, size, facing, count=1):
    width, depth = size
    width *= count
    if kind in ENTRANCES:
        depth += 2
    if kind == "Guardhouse":
        width += 2  # Booth entrance faces local +X beside the arch.
    spans = [round(width, 6), round(depth, 6)]
    return spans if facing in "NS" else spans[::-1]


def item(kind, model, x, z, facing, count=1):
    if not model.startswith(("fob_", "west_ox_")):
        model = "west_ox_" + model
    if model not in MODELS:
        MODELS[model] = built_model(model)
    return dict(kind=kind, model=model, x=x, z=z, facing=facing,
                footprint=footprint(kind, MODELS[model]["size"], facing, count),
                **({"count": count} if count > 1 else {}))


def lot(zone, road, primary, *extras):
    return dict(zone=zone, road=road, parts=[primary, *extras])


def town():
    shops = [
        ("Corner market", "corner_market"), ("Boarded storefront", "strip_boarded"),
        ("Dive bar", "dive_bar"), ("Laundromat", "homes_laundromat"),
        ("Low Bank Market", "strip_market"), ("Bait and pawn", "bait_pawn"),
        ("Slough Tackle", "strip_tackle"), ("Auto repair garage", "shops_garage"),
        ("Diner", "shops_diner"), ("Hardware store", "shops_hardware"),
    ]
    for side, order in [(-1, [(7,), (1, 3), (9,), (1, 4), (8, 1), (5,), (1, 7), (6,)]),
                        (1, [(1,), (0, 1), (7,), (2, 1), (9,), (3, 1), (8,), (1,)])]:
        face = "S" if side < 0 else "N"
        for i, block in enumerate(order):
            x = -9600 + 100*i
            for j, shop in enumerate(block):
                offset = (-17, 17)[j] if len(block) == 2 else (i%3-1)*8
                yield lot("Main Street", "west_ox_main",
                          item(*shops[shop], x+offset, 7950+side*(31+(i+3*j)%7), face),
                          item("Street light" if j else "Utility pole",
                               "street_sodium" if j else "street_pole_a",
                               x+offset+10, 7950+side*15, face))
    yield lot("Church hall", "z8050", item("Bend Church Hall", "strip_hall", -9300, 8088, "N"),
              item("Water tower", "strip_tower", -9275, 8126, "N"))

    def house(x, z, facing, road):
        n = (x*13 + z*7) % 17
        duplex = n in (0, 3, 5, 9, 11, 16)
        dx, dz = DIR[facing]
        primary = item("Duplex" if duplex else "Shotgun house",
                       "homes_duplex" if duplex else "shotgun_house",
                       x, z, facing)
        props = [("Pickup on blocks", "pickup_on_blocks"), ("Tarp fence", "fence_tarp"),
                 ("Lean-to", "corrugated_leanto"), ("Yard junk", "yard_junk"),
                 ("Burn barrel", "burn_barrel"), ("Porch couch", "porch_couch")]
        extras = []
        if n < len(props):
            extras.append(item(*props[n], x-14*dx, z-14*dz, facing))
        return lot("Homes", road, primary, *extras)

    for i in range(8):
        x = -9600 + i*100
        for j in range(9):
            z = 7600+j*100
            if (j == 0 and i < 4) or (j == 8 and i not in (3, 4, 5)) or (i, j) == (3, 5):
                continue
            # Rear halves of shop blocks face the parallel side streets.
            if i == 0 and j in (3, 4):
                # The parallel streets stop a block short of the west road.
                for xx, direction, road in [(-9625, "W", "west_ox_west_road"), (-9575, "E", "x-9550")]:
                    yield house(xx, 7870 if j == 3 else 8030, direction, road)
                continue
            vertical = (i == 0 or (i+j)%2) and j not in (3, 4)
            if j == 8 and i == 3:
                vertical = False
            for s in (-1, 1):
                if (j, s) in ((3, 1), (4, -1)):
                    continue
                for k in (-25, 0, 25):
                    if k == 0 and (i+2*j+s)%4 == 0:
                        continue
                    shift = s*(25+(i+j+k)%4)
                    if vertical:
                        road = "west_ox_west_road" if x+50*s == -9650 else f"x{x+50*s}"
                        yield house(x+shift, z+k, "E" if s > 0 else "W", road)
                    else:
                        yield house(x+k, z+shift, "S" if s > 0 else "N", f"z{z+50*s}")
    for z in (7710, 7740, 7770, 7800, 7830, 7875, 8020, 8130, 8180, 8210, 8260, 8290):
        yield house(-8828, z, "W", "x-8850")

    court = lot("Trailer court", "z7650", item("Court entrance", "street_sign", -9410, 7635, "S"))
    for row in range(3):
        for col in range(9):
            double = (row+col)%5 == 0
            x, z = -9500+col*27, 7520+row*47
            court["parts"].append(item("Double-wide" if double else "Single-wide",
                                       "doublewide" if double else "homes_trailer",
                                       x, z, "E" if row != 1 else "W"))
            if col%3 == row:
                court["parts"].append(item("Yard junk", "yard_junk", x, z+16, "S"))
    for z in range(7530, 7631, 25):
        court["parts"].append(item("Single-wide", "homes_trailer", -9540, z, "S"))
    yield court


def country():
    for i, (x, z, face) in enumerate([(-8860, 9415, "S"), (-8810, 9418, "S"),
                                      (-8752, 9410, "S"), (-8675, 9417, "S"),
                                      (-8850, 9466, "N"), (-8730, 9470, "N"), (-8680, 9465, "N")]):
        yield lot("Toad Hop", "west_ox_lane_toad_hop_row",
                  item("Shuttered house" if i == 2 else "Bottoms house",
                       "bottoms_house_shut" if i == 2 else "bottoms_house", x, z, face),
                  item("Well pump" if i%2 else "Propane tank", "bottoms_pump" if i%2 else "bottoms_propane",
                       x+13, z, face))
    yield lot("Toad Hop", "west_ox_lane_toad_hop", item("Roadside stand", "bottoms_stand", -8796, 9504, "E"))

    # Selected sites near road points, with the barn and crib beside the farmhouse.
    for i, (road, x, z, face) in enumerate([
        ("west_road", -9390, 6315, "S"), ("north_top", -9120, 6322, "S"),
        ("north_top", -9010, 6400, "N"), ("west_road", -9210, 6530, "W"),
        ("north_west", -9390, 6710, "S"), ("north_west", -9450, 6800, "N"),
        ("north_loop", -9130, 6714, "S"), ("north_loop", -8990, 6802, "N"),
        ("north_loop", -8810, 6920, "W"), ("north_strip", -9650, 7010, "W"),
        ("south_farm", -9650, 8760, "W"), ("south_bow", -9570, 9020, "N"),
        ("west_road", -9340, 9090, "S"), ("south_fork", -9550, 9200, "N"),
        ("south_wall", -9600, 9440, "W"), ("south_low", -9340, 9490, "S"),
        ("west_road", -9100, 9330, "W"), ("south_low", -9410, 9630, "W"),
    ]):
        dx, dz = DIR[face]
        road = "west_ox_" + ("" if road == "west_road" else "lane_") + road
        yield lot("Homesteads", road,
                  item("Ranch" if i%3 == 1 else "Farmhouse", "farm_ranch" if i%3 == 1 else "farm_house",
                       x, z, face),
                  item("Pole barn", "farm_pole_barn", x+27*dz, z-27*dx, face),
                  item("Corn crib" if i%2 else "Seed shed", "farm_corn_crib" if i%2 else "farm_seed_shed",
                       x-19*dz, z+19*dx, face))


def military():
    base = lot("FOB Toadhop", "west_ox_west_road", item("East gate", "fob_perimeter_gate", -9680, 7950, "E"))
    parts = base["parts"]
    # Leave the east gate axis clear between the barracks and the vehicle yard.
    for x in (-9935, -9845):
        for z in range(7696, 7873, 44):
            parts.append(item("Barracks", "west_ox_fob_halls_barracks", x, z, "S"))
    for x in (-9880, -9855, -9830, -9805):
        for z, face in [(7995, "S"), (8140, "N")]:
            parts.append(item("Truck parking", "shops_parking", x, z, face))
    for z in (8040, 8065, 8090):
        parts.append(item("Truck parking", "shops_parking", -9805, z, "W"))
    for name, model, x, z, face in [
        ("Command post", "west_ox_fob_halls_command", -9720, 7698, "S"),
        ("Warehouse", "west_ox_fob_halls_warehouse", -9720, 7830, "W"),
        ("Motor pool", "west_ox_fob_halls_motor_pool", -9947, 8060, "E"),
        ("Warehouse", "west_ox_fob_halls_warehouse", -9900, 8198, "N"),
        ("Warehouse", "west_ox_fob_halls_warehouse", -9720, 8050, "W"),
        ("Helipad", "west_ox_fob_halls_helipad", -9740, 8180, "N"),
        ("Guardhouse", "fob_toadhop_gatehouse", -9705, 7947.5, "E"),
        ("Blast barriers", "fob_toadhop_jersey_barrier", -9700, 7980, "E"),
        ("Command post", "fob_command_post", -9775, 7730, "E"),
        ("Comms", "fob_command_comms", -9730, 7740, "S"),
        ("Radar mast", "fob_radar_mast", -9775, 7690, "E"),
        ("Flagpole", "fob_command_flagpole", -9730, 7920, "S"),
        ("Washhouse", "fob_command_washhouse", -9785, 7770, "W"),
        ("Washhouse", "fob_command_washhouse", -9785, 7850, "W"),
        ("Duty hut", "fob_toadhop_barracks", -9950, 7915, "S"),
        ("Duty hut", "fob_toadhop_barracks", -9925, 7915, "S"),
        ("Motor pool", "fob_motor_pool_roof", -9880, 8075, "W"),
        ("Motor pool", "fob_motor_pool_roof", -9880, 8050, "W"),
        ("Fuel", "fob_command_fuel", -9770, 8030, "W"),
        ("Generator", "fob_command_generator", -9770, 8050, "S"),
        ("Landing pad", "fob_helipad_pad", -9805, 8198, "N"),
        ("Floodlight", "fob_light_mast", -9810, 8110, "E"),
        ("Floodlight", "fob_light_mast", -9790, 7925, "W"),
    ]:
        parts.append(item(name, model, x, z, face))
    for x in (-9990.75, -9679.25):
        for z in (7660.25, 8239.75):
            parts.append(item("Corner tower", "fob_toadhop_watchtower", x, z, "E"))
    for x, z, face, length in [(-9835, 7660.25, "N", 308), (-9835, 8239.75, "S", 308),
                               (-9990, 7950, "W", 576), (-9680, 7804, "E", 284), (-9680, 8096, "E", 284)]:
        parts.append(item("Hesco run", "fob_toadhop_hesco_wall", x, z, face, count=length//4))
    yield base

    # The approach itself is the inspection pavement. Stagger portals along X
    # so adjacent uprights never share space. Keep gatehouse frontage open.
    yield lot("Checkpoint", "west_ox_bridge",
              item("Bridge gatehouse", "fob_bridgehead_gatehouse", -8500, 7933, "S"),
              item("Checkpoint sign", "fob_bridgehead_sign", -8462, 7930, "E"),
              item("Floodlight", "fob_light_mast", -8520, 7925, "S"),
              *inspection())


def inspection():
    for side, face in ((-1, "E"), (1, "W")):
        divider = ground.MAIN + side*3.5
        yield item("Inspection canopy", "fob_bridgehead_canopy", -8500 + side*12, divider, face)
        for n in range(2):
            x = -8500 + side*(22 + 6*n)
            yield item("Scanner", "fob_bridgehead_scanner", x, ground.MAIN + side*(1.75+3.5*n), face)
            yield item("Raised arm", "fob_bridgehead_arm_up", x+side*2, divider, face)
        yield item("Chicane", "fob_bridgehead_chicane", -8500 + side*36, divider, "N")


def closed_corners(parts):
    towers = [box(p) for p in parts if p["kind"] == "Corner tower"]
    walls = [box(p) for p in parts if p["kind"] == "Hesco run"]
    def joins(t, w):
        dx, dz = (min(t[k+2], w[k+2]) - max(t[k], w[k]) for k in (0, 1))
        return min(dx, dz) >= 0 and max(dx, dz) >= 1.19
    return len(towers) == 4 and all(any(joins(t, w) for w in walls if (w[2]-w[0] > w[3]-w[1]) == horizontal)
                                    for t in towers for horizontal in (True, False))


LAND = earth.Land(REGION)
# Keep the entire bank face clear, even where the cut is still above water.
BANKS = [level["line"] for work in REGION["earthworks"]
         if work["name"] in ("oxgate_water", "oxgate_bigriver", "oxgate_gorge", "oxgate_gorge_south")
         for level in work["levels"]]
HELD = {tuple(c) for water in REGION["waters"] for c in water["cells"]}


def dry(rect):
    x0, z0, x1, z1 = rect
    if any(ground.inside(rect[:2], poly) or crosses(rect, poly+[poly[0]]) for poly in BANKS):
        return False
    # Corner interpolation is monotone within a cell. Include any cell boundaries.
    def samples(a, b):
        return [a, b] + [i*100-50 for i in range(round(a/100), round(b/100)+2) if a < i*100-50 < b]
    return all(LAND.at((x, z)) > 0 and (round(x/100), round(z/100)) not in HELD
               for x in samples(x0, x1) for z in samples(z0, z1))


@lru_cache(None)
def dry_panels():
    return tuple(z for z in range(5455, 10350, 10) if dry((-10049, z-5, -10042, z+5)))


def perimeter():
    # Individual panel heights on the unrolled outer 9 m of the map (square.gd).
    panels = dry_panels()
    for z in panels:
        yield dict(item("Wall panel", "fob_perimeter_wall", -10048, z, "E"),
                   y=round(LAND.at((-10048, z)), 3))
    for z in range(5650, 10350, 300):
        for pos in ([z, z+150] if 7750 <= z <= 8050 else [z]):
            if not all(k in panels for k in range(pos-5, pos+26, 10)):
                continue
            for name, model, at in [("Watchtower", "fob_toadhop_watchtower", pos),
                                    ("Floodlight", "fob_light_mast", pos+20)]:
                yield dict(item(name, model, -10044, at, "E"), y=round(LAND.at((-10044, at)), 3))


def box(p):
    x, z = p["x"], p["z"]
    w, d = p["footprint"]
    return x-w/2, z-d/2, x+w/2, z+d/2


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def hits(rect, a, b, margin=0):
    """Clip a segment against the whole rectangle, expanded by a square safety margin."""
    lo, hi = 0, 1
    for i in (0, 1):
        left, right = rect[i]-margin-a[i], rect[i+2]+margin-a[i]
        step = b[i]-a[i]
        if not step:
            if left > 0 or right < 0:
                return False
        else:
            u, v = left/step, right/step
            lo, hi = max(lo, min(u, v)), min(hi, max(u, v))
            if lo > hi:
                return False
    return True


def crosses(r, line, margin=0):
    return any(hits(r, a, b, margin) for a, b in zip(line, line[1:]))


def terrain(r):
    if crosses(r, ground.LEVEE, BANK):
        return "levee"
    for poly in WET:
        if ground.inside(r[:2], poly) or crosses(r, poly+[poly[0]]):
            return "slough"


# Local X at the steps or door, from the makers. Also retain the centre approach.
OFFSETS = {
    "Shotgun house": [-1.04], "Duplex": [-1.5, 1.5], "Bottoms house": [-1.5],
    "Corner market": [1.34], "Dive bar": [-1.45], "Bait and pawn": [.55],
    "Laundromat": [2.5], "Bend Church Hall": [1.3], "Bridge gatehouse": [2.1],
}


def frontage(site, offset=0):
    """Ray from the front door to the named centerline, limited to a short driveway."""
    p = site["parts"][0]
    dx, dz = DIR[p["facing"]]
    axis = 0 if dx else 1
    origin = [p["x"] + dz*offset, p["z"] - dx*offset]
    origin[axis] += (dx+dz)*p["footprint"][axis]/2
    road = ROADS[site["road"]][1]
    distances = []
    for a, b in zip(road, road[1:]):
        other = 1-axis
        span = b[other]-a[other]
        if not span:
            continue
        t = (origin[other]-a[other])/span
        d = (a[axis]+t*(b[axis]-a[axis])-origin[axis])*(dx+dz)
        if 0 <= t <= 1 and 0 < d <= (55 if site["zone"] == "Homesteads" else 32):
            distances.append(d)
    if distances:
        d = min(distances)
        x, z = origin
        return (min(x, x+d*dx)-abs(dz), min(z, z+d*dz)-abs(dx),
                max(x, x+d*dx)+abs(dz), max(z, z+d*dz)+abs(dx))


def check(lots, wall):
    errors = []
    if wall != list(perimeter()) or not wall or any(not dry(box(p)) for p in wall):
        errors.append("Perimeter must follow surveyed dry panels and heights, clear of river and lake banks")
    fobs = [s for s in lots if s["zone"] == "FOB Toadhop"]
    if len(fobs) != 1 or not closed_corners(fobs[0]["parts"]):
        errors.append("Each FOB corner must meet two perpendicular walls across their full thickness")
    checkpoints = [s for s in lots if s["zone"] == "Checkpoint"]
    controls = list(inspection())
    if len(checkpoints) != 1 or checkpoints[0]["parts"][3:] != controls:
        errors.append("All four through lanes must pass under the checkpoint portals")
    measured = {}
    built = any(GLB.glob("*.glb"))
    parts = [(p, box(p)) for p in wall+[p for site in lots for p in site["parts"]]]
    for i, (p, rect) in enumerate(parts):
        label = f"{p['kind']} ({p['x']}, {p['z']})"
        model = MODELS.get(p["model"])
        count = p.get("count", 1)
        if not model or not isinstance(count, int) or count < 1:
            errors.append(f"{label} missing model dimensions or invalid count")
        else:
            if p["footprint"] != footprint(p["kind"], model["size"], p["facing"], count):
                errors.append(f"{label} footprint does not match model and clearance")
            name = p["model"]
            if name not in measured:
                try:
                    measured[name] = built_model(name) if built else model
                except FileNotFoundError:
                    errors.append(f"{label} missing {name}.glb")
                    measured[name] = model
                if measured[name] != model:
                    errors.append(f"{name} saved bounds differ from built GLB")
            # Check containment independently of the footprint generator, in local axes.
            width, depth = measured[name]["size"]
            across, along = p["footprint"]
            if p["facing"] in "EW":
                across, along = along, across
            if across + 1e-6 < width*count or along + 1e-6 < depth:
                errors.append(f"{label} footprint too small for {count} x {name}")
        obstacle = terrain(rect)
        if obstacle:
            errors.append(f"{label} on {obstacle}")
        for name, (half, line) in ROADS.items():
            if name == "west_ox_bridge" and p in controls:
                continue  # Only the exact, lane-aligned inspection hardware occupies this way.
            if crosses(rect, line, half):
                errors.append(f"{label} on road {name}")
        for q, other in parts[:i]:
            if overlaps(rect, other):
                errors.append(f"{label} overlaps {q['kind']} ({q['x']}, {q['z']})")
    for site in lots:
        p = site["parts"][0]
        for offset in [0, *OFFSETS.get(p["kind"], [])]:
            drive = frontage(site, offset)
            if not drive or terrain(drive) or any(q is not p and overlaps(drive, r) for q, r in parts):
                errors.append(f"No clear frontage to {site['road']} for {p['kind']} at {p['x']}, {p['z']}")
                break
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--break", dest="fault", choices=["road", "levee", "slough", "overlap", "frontage", "fit"])
    parser.add_argument("--check", action="store_true", help="Validate saved lots against GLBs when available")
    args = parser.parse_args()
    fault = args.fault
    if args.check or not any(GLB.glob("*.glb")):
        plan = json.loads((OUT / "lots.json").read_text())
        MODELS.update(plan["models"])
    if args.check:
        if plan["road_half_widths"] != {name: half for name, (half, _) in ROADS.items()}:
            print("Stale road reservations")
            return 1
        lots, wall = plan["lots"], plan["perimeter"]
    else:
        lots = [*town(), *country(), *military()]
        wall = list(perimeter())
    first = lots[0]["parts"][0]
    if fault == "overlap":
        lots[0]["parts"].append(first.copy())
    elif fault == "fit":
        first["footprint"][0] = 1
    elif fault == "frontage":
        first["facing"] = "N"
    elif fault:
        first["x"], first["z"] = {"road": (-9600, 7950), "levee": (-8790, 7790),
                                  "slough": (-9150, 8850)}[fault]
    errors = check(lots, wall)
    if errors:
        print(*errors, sep="\n")
        print("WEST_OX_LOTS: FAIL")
        return 1
    if fault:
        raise RuntimeError("Undetected fault")
    if not args.check:
        write(lots, wall)
    print("WEST_OX_LOTS: PASS")
    return 0


def font(size):
    return ImageFont.load_default(size=size)


def panel(lots, wall, bounds, scale):
    left, top, right, bottom = bounds
    size = round((right-left)*scale), round((bottom-top)*scale)
    view = Image.new("RGB", size, "#e1e4ce")
    pen = ImageDraw.Draw(view)

    def xy(x, z):
        return round((x-left)*scale), round((z-top)*scale)

    def line(points, half, color):
        pen.line([xy(*p) for p in points], fill=color, width=max(1, round(2*half*scale)), joint="curve")

    for s in ground.SLOUGHS:
        pen.polygon([xy(*p) for p in s["line"]], COLORS["Slough"])
        for pool in ground.pools(s):
            pen.polygon([xy(*p) for p in pool], "#488694")
    line(ground.LEVEE, BANK, COLORS["Levee"])
    line(ground.LEVEE, 3, "#e3ddb3")
    for half, run in ROADS.values():
        line(run, half, COLORS["Road"])

    def draw(p, zone):
        x, z, u, v = box(p)
        a, b = xy(x, z)
        c, d = xy(u, v)
        pen.rectangle((a, b, max(a+1, c), max(b+1, d)), COLORS[zone])
        if scale > 1 and zone == "FOB Toadhop" and p["model"].startswith("west_ox_fob_halls_"):
            label = {"Helipad": "H", "Command post": "HQ", "Motor pool": "MOTOR\nPOOL",
                     "Warehouse": "STORE", "Barracks": "BARRACKS"}[p["kind"]]
            pen.text(xy(p["x"], p["z"]), label, font=font(26 if label == "H" else 12),
                     fill="white", anchor="mm", align="center")
        if min(c-a, d-b) >= 5 and p["kind"] in ENTRANCES:
            dx, dz = DIR[p["facing"]]
            ex, ey = (a+c+dx*(c-a-4))/2, (b+d+dz*(d-b-4))/2
            tick = min(3, (abs(dz)*(c-a)+abs(dx)*(d-b)-2)/2)
            pen.line((ex-tick*dz, ey-tick*dx, ex+tick*dz, ey+tick*dx), "#fff5d9", 2)

    for p in wall:
        draw(p, "Perimeter")
    for site in lots:
        for i, p in enumerate(site["parts"]):
            small = i and site["zone"] in ("Homes", "Main Street", "Toad Hop", "Church hall")
            draw(p, "Yard / utility" if small or p["kind"] == "Yard junk" else site["zone"])
    if left < -8450 < right:
        line([(-8450, 7950), (-8050, 7950)], 6, "#7893a3")
        pen.text(xy(-8435, 7998), "BRIDGE", font=font(18), fill=INK)
    if scale > 1:
        for x, z, title in [(-9840, 7950, "FOB TOADHOP"), (-9225, 7950, "MAIN STREET"),
                            (-9420, 7478, "TRAILER COURT"), (-9310, 8118, "HALL"),
                            (-9180, 8510, "LEVEE TRAIL")]:
            pen.text(xy(x, z), title, font=font(18), fill=INK, anchor="mm")
    else:
        for x, z, label in [(-9800, 6090, "NORTH FARMS"), (-9800, 8500, "WEST OX"),
                            (-8700, 7798, "CHECKPOINT"), (-8990, 9320, "TOAD HOP"),
                            (-9800, 9820, "SOUTH FARMS")]:
            pen.text(xy(x, z), label, font=font(18), fill=INK)
    length = 500 if scale < 1 else 100
    y = size[1]-23
    start = 65 if scale < 1.5 else 24
    pen.line((start, y, start+length*scale, y), INK, 5)
    pen.text((start, y-28), f"{length} m", font=font(18), fill=INK)
    return view


def write(lots, wall):
    all_parts = wall + [p for site in lots for p in site["parts"]]
    missing = sorted({p["kind"] for p in all_parts if p["model"] is None})
    counts = Counter(site["zone"] for site in lots)
    print(f"{len(lots)} lots, {len(all_parts)} footprints. Lots by area: {dict(counts)}")
    print("No model:", ", ".join(missing) or "none")
    plan = dict(
        units="World metres. Centers at x east, z south. Footprint is [x span, z span] after facing.",
        scope="GLB size and center in local [x,z], +Z faces the stated direction. Repeat count along local X.",
        clearance="Center bounds in footprint after reserving 2 m at +Z for entrances, +X for Guardhouse. Other parts have no added margin.",
        entrance_kinds=sorted(ENTRANCES), approach_offsets_local_x=OFFSETS, models=dict(sorted(MODELS.items())),
        frontage="First part faces the named road. Other parts share its lot. Perimeter is linear infrastructure.",
        roads="Grid IDs give axis and world coordinate. Named ways follow the ground audit.",
        road_half_widths={name: half for name, (half, _) in ROADS.items()},
        missing_models=missing, lots=lots, perimeter=wall)
    sheet = Image.new("RGB", (2470, 2240), "#f8f6ed")
    pen = ImageDraw.Draw(sheet)
    pen.rectangle((0, 0, 2470, 106), INK)
    pen.text((44, 21), "WEST OX    /    Lot plan", font=font(50), fill="white")
    pen.text((2420, 53), "NAM-92     +     NORTH UP     +     WORLD METRES", font=font(25),
             anchor="rm", fill="#d5e4d6")
    for x, y, title, bounds, scale in [
        (44, 182, "01    Western perimeter and farms", (-10100, 5400, -8000, 10400), .4),
        (924, 182, "02    Town and garrison", (-10080, 7370, -8750, 8600), 1.125),
        (924, 1640, "03    Toad Hop", (-8910, 9370, -8610, 9580), 1.9),
        (1524, 1640, "04    Bridge checkpoint", (-8610, 7830, -8390, 8030), 2),
    ]:
        pen.text((x, y-51), title, fill=INK, font=font(30))
        sheet.paste(panel(lots, wall, bounds, scale), (x, y))
    pen.text((2000, 1589), "Key", fill=INK, font=font(30))
    for i, (name, color) in enumerate(COLORS.items()):
        y = 1640 + i*39
        pen.rectangle((2000, y, 2036, y+23), color, outline=INK)
        pen.text((2056, y-3), name, fill=INK, font=font(24))
    pen.text((924, 2088), f"{len(lots)} lots   /   {len(all_parts)} footprints including perimeter", fill=INK, font=font(27))
    pen.text((924, 2134), "Light ticks mark the approach side of buildings.", fill=INK, font=font(23))
    pen.text((924, 2170), "Footprints include 2 m beyond the model at entrances.", fill=INK, font=font(21))
    sheet.save(OUT / "lots.png")
    (OUT / "lots.json").write_text(json.dumps(plan, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
