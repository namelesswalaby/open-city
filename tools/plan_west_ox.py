#!/usr/bin/env python3
"""NAM-92. Offline site plan only. Run with --break=road etc. to test without writing."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import make_west_ox as ground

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


def ground_plan():
    # Reserve both sidewalks and the full future four-lane bridge approach.
    roads = {"row_5_1": (12, [(ground.WIDE, ground.MAIN), (ground.RIVER_ROAD, ground.MAIN)])}
    for a, b in ground.STREETS:
        run = [(100*i-50, 100*j-50) for i, j in (a, b)]
        axis = 0 if a[0] == b[0] else 1
        roads["xz"[axis] + str(run[0][axis])] = (8, run)
    for way in ground.ways():
        if way["kind"] != "levee_trail":
            half = {"main_street": 12, "country": 7, "dirt_track": 5}[way["kind"]]
            roads[way["name"]] = half, way["run"]
    wet = [line for s in ground.SLOUGHS for line in [s["line"], *ground.pools(s)]]
    return roads, wet


ROADS, WET = ground_plan()
BANK = ground.CREST_HALF + ground.LEVEE_FACE


def item(kind, model, x, z, facing, width, depth):
    if model and not model.startswith("fob_"):
        model = "west_ox_" + model
    return dict(kind=kind, model=model, x=x, z=z, facing=facing,
                footprint=[width, depth] if facing in "NS" else [depth, width])


def lot(zone, road, primary, *extras):
    return dict(zone=zone, road=road, parts=[primary, *extras])


def town():
    shops = [
        ("Corner market", "corner_market"), ("Boarded storefront", "strip_boarded"),
        ("Dive bar", "dive_bar"), ("Laundromat", "homes_laundromat"),
        ("Low Bank Market", "strip_market"), ("Bait and pawn", "bait_pawn"),
        ("Slough Tackle", "strip_tackle"), ("Auto repair garage", None),
        ("Diner", None), ("Hardware store", None),
    ]
    sizes = [(22, 20), (14, 16), (24, 20), (14, 14), (16, 20),
             (20, 20), (14, 16), (26, 25), (22, 18), (28, 24)]
    for side, order in [(-1, [(7,), (1, 3), (9,), (1, 4), (8, 1), (5,), (1, 7), (6,)]),
                        (1, [(1,), (0, 1), (7,), (2, 1), (9,), (3, 1), (8,), (1,)])]:
        face = "S" if side < 0 else "N"
        for i, block in enumerate(order):
            x = -9600 + 100*i
            for j, shop in enumerate(block):
                offset = (-17, 17)[j] if len(block) == 2 else (i%3-1)*8
                yield lot("Main Street", "west_ox_main",
                          item(*shops[shop], x+offset, 7950+side*(31+(i+3*j)%7), face, *sizes[shop]),
                          item("Street light" if j else "Utility pole",
                               "street_sodium" if j else "street_pole_a",
                               x+offset+10, 7950+side*15, face, 2, 2))
    yield lot("Church hall", "z8050", item("Bend Church Hall", "strip_hall", -9300, 8088, "N", 24, 32),
              item("Water tower", "strip_tower", -9275, 8126, "N", 18, 18))

    def house(x, z, facing, road):
        n = (x*13 + z*7) % 17
        duplex = n in (0, 3, 5, 9, 11, 16)
        dx, dz = DIR[facing]
        primary = item("Duplex" if duplex else "Shotgun house",
                       "homes_duplex" if duplex else "shotgun_house",
                       x, z, facing, 14 if duplex else 10, 16)
        props = [("Pickup on blocks", "pickup_on_blocks"), ("Tarp fence", "fence_tarp"),
                 ("Lean-to", "corrugated_leanto"), ("Yard junk", "yard_junk"),
                 ("Burn barrel", "burn_barrel"), ("Porch couch", "porch_couch")]
        extras = []
        if n < len(props):
            extras.append(item(*props[n], x-14*dx, z-14*dz, facing, 8, 6))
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

    court = lot("Trailer court", "z7650", item("Court entrance", "street_sign", -9410, 7635, "S", 2, 2))
    for row in range(3):
        for col in range(9):
            double = (row+col)%5 == 0
            x, z = -9500+col*27, 7520+row*47
            court["parts"].append(item("Double-wide" if double else "Single-wide",
                                       "doublewide" if double else "homes_trailer",
                                       x, z, "E" if row != 1 else "W", 22, 12 if double else 8))
            if col%3 == row:
                court["parts"].append(item("Yard junk", "yard_junk", x, z+16, "S", 6, 5))
    for z in range(7530, 7631, 25):
        court["parts"].append(item("Single-wide", "homes_trailer", -9540, z, "S", 20, 8))
    yield court


def country():
    for i, (x, z, face) in enumerate([(-8860, 9415, "S"), (-8810, 9418, "S"),
                                      (-8752, 9410, "S"), (-8675, 9417, "S"),
                                      (-8850, 9466, "N"), (-8730, 9470, "N"), (-8680, 9465, "N")]):
        yield lot("Toad Hop", "west_ox_lane_toad_hop_row",
                  item("Shuttered house" if i == 2 else "Bottoms house",
                       "bottoms_house_shut" if i == 2 else "bottoms_house", x, z, face, 16, 18),
                  item("Well pump" if i%2 else "Propane tank", "bottoms_pump" if i%2 else "bottoms_propane",
                       x+13, z, face, 5, 4))
    yield lot("Toad Hop", "west_ox_lane_toad_hop", item("Roadside stand", "bottoms_stand", -8796, 9504, "E", 9, 7))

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
                       x, z, face, 17, 16),
                  item("Pole barn", "farm_pole_barn", x+27*dz, z-27*dx, face, 18, 26),
                  item("Corn crib" if i%2 else "Seed shed", "farm_corn_crib" if i%2 else "farm_seed_shed",
                       x-19*dz, z+19*dx, face, 10, 12))


def military():
    base = lot("FOB Toadhop", "west_ox_west_road", item("East gate", "fob_perimeter_gate", -9680, 7950, "E", 32, 6))
    parts = base["parts"]
    for x in (-9925, -9835):
        for z in range(7710, 7891, 45):
            parts.append(item("Barracks", "fob_toadhop_barracks", x, z, "S", 68, 25))
    for name, model, x, z, face, w, d in [
        ("Guardhouse", "toadhop_gatehouse", -9705, 7918, "E", 18, 16),
        ("Blast barriers", "toadhop_jersey_barrier", -9700, 7980, "E", 18, 3),
        ("Command post", "command_post", -9740, 7840, "E", 65, 40),
        ("Comms", "command_comms", -9730, 7760, "S", 28, 24),
        ("Radar mast", "radar_mast", -9704, 7700, "E", 14, 14),
        ("Flagpole", "command_flagpole", -9730, 7920, "S", 4, 4),
        ("Washhouse", "command_washhouse", -9750, 7705, "W", 36, 24),
        ("Motor pool", "motor_pool_roof", -9930, 8060, "E", 130, 49),
        ("Motor pool", "motor_pool_roof", -9880, 8185, "N", 130, 42),
        ("Truck parking", None, -9850, 8050, "W", 90, 60),
        ("Fuel", "command_fuel", -9780, 8000, "W", 24, 20),
        ("Generator", "command_generator", -9730, 8010, "S", 22, 18),
        ("Helipad", "helipad_pad", -9750, 8150, "N", 82, 82),
        ("Floodlight", "light_mast", -9810, 8110, "E", 6, 6),
        ("Floodlight", "light_mast", -9790, 7925, "W", 6, 6),
    ]:
        parts.append(item(name, "fob_"+model if model else None, x, z, face, w, d))
    for x in (-9990, -9680):
        for z in (7660, 8240):
            parts.append(item("Corner tower", "fob_toadhop_watchtower", x, z, "E", 16, 16))
    for x, z, face, length in [(-9835, 7660, "N", 294), (-9835, 8240, "S", 294),
                               (-9990, 7950, "W", 564), (-9680, 7801, "E", 266), (-9680, 8099, "E", 266)]:
        parts.append(item("Hesco run", "fob_toadhop_hesco_wall", x, z, face, length, 4))
    yield base

    # One roadside inspection bay. Keep the through lanes clear, including the arm.
    yield lot("Checkpoint", "row_5_1",
              item("Bridge gatehouse", "fob_bridgehead_gatehouse", -8500, 7925, "S", 14, 12),
              item("Inspection canopy", "fob_bridgehead_canopy", -8500, 7900, "E", 18, 26),
              item("Scanner", "fob_bridgehead_scanner", -8480, 7900, "E", 8, 6),
              item("Raised arm", "fob_bridgehead_arm_up", -8470, 7900, "E", 4, 4),
              item("Chicane", "fob_bridgehead_chicane", -8530, 7900, "W", 18, 16),
              item("Checkpoint sign", "fob_bridgehead_sign", -8462, 7930, "E", 6, 3),
              item("Floodlight", "fob_light_mast", -8520, 7925, "S", 5, 5))


def perimeter():
    # Continuous panel runs along the inside of the extent. No patrol road.
    yield item("Wall run", "fob_perimeter_wall", -10048, 7900, "E", 4900, 4)
    for z in range(5650, 10350, 300):
        for pos in ([z, z+150] if 7750 <= z <= 8050 else [z]):
            yield item("Watchtower", "fob_toadhop_watchtower", -10035, pos, "E", 18, 18)
            yield item("Floodlight", "fob_light_mast", -10036, pos+20, "E", 6, 6)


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


def frontage(site):
    """Ray from the front door to the named centerline, limited to a short driveway."""
    p = site["parts"][0]
    dx, dz = DIR[p["facing"]]
    axis = 0 if dx else 1
    origin = [p["x"], p["z"]]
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
    parts = [(p, box(p)) for p in wall+[p for site in lots for p in site["parts"]]]
    for i, (p, rect) in enumerate(parts):
        label = f"{p['kind']} ({p['x']}, {p['z']})"
        obstacle = terrain(rect)
        if obstacle:
            errors.append(f"{label} on {obstacle}")
        for name, (half, line) in ROADS.items():
            if crosses(rect, line, half):
                errors.append(f"{label} on road {name}")
        for q, other in parts[:i]:
            if overlaps(rect, other):
                errors.append(f"{label} overlaps {q['kind']} ({q['x']}, {q['z']})")
    for site in lots:
        p = site["parts"][0]
        drive = frontage(site)
        if not drive or terrain(drive) or any(q is not p and overlaps(drive, r) for q, r in parts):
            errors.append(f"No clear frontage to {site['road']} for {p['kind']} at {p['x']}, {p['z']}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--break", dest="fault", choices=["road", "levee", "slough", "overlap", "frontage"])
    fault = parser.parse_args().fault
    lots = [*town(), *country(), *military()]
    wall = list(perimeter())
    first = lots[0]["parts"][0]
    if fault == "overlap":
        lots[0]["parts"].append(first.copy())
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
        if min(c-a, d-b) >= 9:
            dx, dz = DIR[p["facing"]]
            ex, ey = (a+c+dx*(c-a-4))/2, (b+d+dz*(d-b-4))/2
            pen.line((ex-3*dz, ey-3*dx, ex+3*dz, ey+3*dx), "#fff5d9", 2)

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
                            (-9750, 8150, "H"), (-9180, 8510, "LEVEE TRAIL")]:
            pen.text(xy(x, z), title, font=font(18), fill="white" if title == "H" else INK, anchor="mm")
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
        scope="Planning envelopes, not measured meshes. Wall and barrier runs are groups of panels.",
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
    pen.text((924, 2134), "Light ticks mark facing on larger footprints.", fill=INK, font=font(23))
    pen.text((924, 2170), "Dimensions reserve space for placement. Verify against meshes before building.", fill=INK, font=font(21))
    sheet.save(OUT / "lots.png")
    (OUT / "lots.json").write_text(json.dumps(plan, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
